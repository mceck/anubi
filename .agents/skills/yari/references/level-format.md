# Map builder level language (state version 4)

The parser is `parse_state_line` in the map builder (`src/tools/map_builder.c` in the yari
repo); the writers are `append_level_state` and `append_level_gen_state`. When this file
and the code disagree, the code wins.

## Contents

- [Syntax](#syntax)
- [level_gen.h directives](#level_genh-directives): `version`, `player_collision`, `layer`,
  `kind_def`, `anim`, `init_fn` / `update_fn` / `cleanup_fn`
- [Level directives](#level-directives): `size`, `surface`, `player_pos`, `level_suffix`,
  `wall`, `floor` / `ceil`, `entity`, `trigger`
- [Worked example](#worked-example)
- [What --regen checks](#what---regen-checks)

## Syntax

```
// MAP_BUILDER_STATE_BEGIN
// <directive> <field> <field> ...
// MAP_BUILDER_STATE_END
```

- One directive per line, fields separated by spaces. The leading `//` is optional for
  the parser, but keep it: the block lives in a C header.
- Lines can be in any order, except that `size` must come before `wall`, `floor` and
  `ceil`. Regen rewrites the block in canonical order: header lines, then walls,
  floors and ceilings row by row, then entities and triggers in their original order.
- Texture fields take a symbol `tx_<file name without extension>` of a **64x64** image in
  the assets directory passed to the map builder. `NULL_ASSET` or `0` means "no texture".
- Names (entities, animations, triggers) become C identifiers: they are lowercased and
  any run of characters other than letters, digits and `_` becomes `_`. Layer names are
  uppercased the same way. Use valid identifiers to begin with, unique per level.
- Hex fields (`0x...`) are 32-bit masks or colors; floats are written with up to 9
  significant digits.

## level_gen.h directives

Shared by every level in the directory. Regen of any level rewrites `level_gen.h` too.

### `version <n>`
Format version; regen writes `4`. Versions 1 to 4 are accepted.

### `player_collision <radius> <mask>`
- `radius`: player collision radius in map units (default `0.15`) ->
  `YR_PLAYER_COLLISION_THRESHOLD`.
- `mask`: the layers the player collides with. Generates
  `YR_CMSK_PLAYER = YR_CMSK_ALL & ~YR_CMSK_<LAYER>` for every layer whose bit is clear.
  `0xFFFFFFFF` collides with everything. Example: `0xFFFFFFCD` clears bits 1 and 4, so the
  player passes through `PICKUP` (1) and `PROJECTILE` (4).

### `layer <NAME> <bit>`
A collision layer: `#define YR_CMSK_<NAME> (1u << bit)`. `bit` is 1..30 and unique; bit 0
is `YR_CMSK_WALL`. `NONE`, `WALL` and `ALL` are reserved names. An entity's
`collision_mask` says which layers it is on, and collision queries in game code match
against them (`yr_check_collision(ctx, pos, r, YR_CMSK_ENEMY | YR_CMSK_WALL)`).

### `kind_def <NAME> <id>`
`#define YR_KIND_<NAME> <id>`; entities carry the id in their `kind` field. `0` is
`YR_KIND_DEFAULT` and needs no definition. The name is copied as is: write it as an
uppercase C identifier.

### `anim <name> <seconds> <count> <frame>...`
A looping or one-shot animation: `count` texture symbols (up to 64), each shown for
`seconds` (minimum 0.001). Generates `<NAME>_ANIM_FRAMES[]` and
`static const YrAnimation <NAME>_ANIM` (name uppercased). Entities reference it by its
lowercase name in their `animation` field.

### `init_fn <name>`, `update_fn <name>`, `cleanup_fn <name>`
Callback names, emitted as forward declarations in `level_gen.h`:

```c
void <init>(YrEntity *self, void *data);
void <update>(YrContext *ctx, YrEntity *self, size_t index);
void <cleanup>(YrEntity *self);
```

Any callback an `entity` line names is added here automatically on regen, and names are
never removed automatically. Every declared callback must be implemented in game code
if anything references it, otherwise linking fails.

## Level directives

### `size <cols> <rows>`
Map size, each 1..255. Required. Generates `YR_MAP_COLS[_SFX]` / `YR_MAP_ROWS[_SFX]`.

### `surface floor <texture>` / `surface ceil <texture>`
Default floor and ceiling textures, used wherever no per-cell `floor`/`ceil` line
overrides them. `NULL_ASSET` draws black. Generates `YR_<LEVEL>_FLOOR` / `YR_<LEVEL>_CEIL`
(`YR_LEVEL_FLOOR` / `YR_LEVEL_CEIL` without suffix).

### `player_pos <x> <y> <dir_x> <dir_y>`
Player start position (map units, usually a cell centre like `4.5 37.5`) and facing
direction (normalized on output; `0 -1` faces decreasing `y`, i.e. up the map). It must
be inside the map, outside closed walls, and the direction must not be `0 0`.
Generates `init_camera[_sfx]()` and `init_camera_pos[_sfx](pos)`.

### `level_suffix <0|1>`
`1` appends the level file name to every generated level symbol: `load_level1`,
`create_key_level1`, `trigger_boss_level1`, `YR_MAP_COLS_LEVEL1`... Use `1` whenever more
than one level header is included in the same C file. With `0`: `load_level`,
`create_key`, `trigger_boss`, `YR_MAP_COLS`.

### `wall <x> <y> <kind> <textured> <texture|color> <slide_x> <slide_y> <transparent>`
One non-empty cell; cells without a `wall` line are empty.

| Field | Values |
| --- | --- |
| `x y` | cell, `0 <= x < cols`, `0 <= y < rows` |
| `kind` | `1` full block, `2` thin horizontal bar (`━`, spans the cell's width), `3` thin vertical bar (`▕`), `4` thin X, `5` diagonal `\`, `6` diagonal `/` (`0` empty is never written) |
| `textured` | `1`: next field is a texture symbol. `0`: next field is a solid color `0xRRGGBBAA` |
| `slide_x slide_y` | -128..127, in 128ths of the cell (see below) |
| `transparent` | `1`: textured wall drawn like a sprite, so its transparent pixels show what's behind (bars, grates, windows) |

Slides: on a **full** block, a positive slide recedes the cell's low corner on that axis
and a negative slide recedes the high corner, by `slide/128` of the cell. Use it for
doors (`64` = half open, `127` almost fully open; game code animates the door by changing
`slide_x`/`slide_y` in `ctx->map.walls` at runtime). On **thin bars**, a slide along the
bar's own axis shortens it the same way, while a slide across it moves the bar within the
cell (`0` centred, `-128`/`127` at either edge).

Older forms still load: 7 fields (no `transparent`) and `wall <x> <y> <texture>` (a full
textured wall).

### `floor <x> <y> <texture>` / `ceil <x> <y> <texture>`
Per-cell floor or ceiling texture overriding `surface`, e.g. a rug, a puddle, a skylight.
Only cells that differ from the default need a line.

### `entity` - 16 fields

```
entity <name> <texture> <x> <y> <vscale> <hscale> <vmove> <disabled> <radius> <mask> <exported> <update_fn> <kind> <cleanup_fn> <init_fn> <animation>
```

| # | Field | Meaning |
| --- | --- | --- |
| 1 | `name` | C identifier, unique in the level: `create_<name>[_sfx]` and friends |
| 2 | `texture` | sprite texture symbol (the first frame if an animation plays) |
| 3-4 | `x y` | position in map units, inside the map |
| 5 | `vscale` | vertical scale offset: `0` normal, `-0.5` half height, `> 0` taller |
| 6 | `hscale` | horizontal scale offset, same scale |
| 7 | `vmove` | vertical shift, positive is down. A half-size sprite (`-0.5 -0.5`) sits on the floor with `0.25` |
| 8 | `disabled` | `1` = present but skipped by rendering, collisions and `update` until game code clears it |
| 9 | `radius` | collision radius (editor default `0.4`) |
| 10 | `mask` | collision layers the entity is on, hex (`0x00000004` = bit 2). `0` = it collides with nothing |
| 11 | `exported` | `1` = spawned by `load_*`. `0` = template only: spawned by game code through its factory |
| 12 | `update_fn` | per-frame callback name, or `-` |
| 13 | `kind` | kind id, `0` for default |
| 14 | `cleanup_fn` | callback name, or `-` |
| 15 | `init_fn` | callback name, or `-` |
| 16 | `animation` | animation name (lowercase, from an `anim` line) looped from spawn, or `-` |

Fields 12 and 14-16 use `-` for "none". Older lines with 11 to 15 fields still load.

Generated per entity:

```c
static const YrEntity <name>[_sfx]_template = {...};
YrEntity create_<name>[_sfx]_pos(Vector2 pos, void *data /*, init, update, cleanup */);
YrEntity create_<name>[_sfx](void *data /*, init, update, cleanup */);  // at its placed position
```

The commented parameters exist only for the callbacks the line leaves as `-`, in the
order init, update, cleanup. The factories also start the entity's animation.

### `trigger <name> <shape> <cooldown> <once> <shape fields>`

| Shape | Fields | Inside when |
| --- | --- | --- |
| `rect` | `x y w h` (integers) | `x <= px <= x+w` and `y <= py <= y+h` |
| `circle` | `cx cy radius` (floats) | distance from the centre `<= radius` |
| `poly` | `n x1 y1 ... xn yn` (integers, `n >= 3`, up to 64 points) | point inside the polygon |

- `once 1`: fires the first time the position is inside, then never again until the
  level is reloaded (`load_*` resets it). `cooldown` is ignored.
- `once 0`, `cooldown 0`: true on every frame the position is inside.
- `once 0`, `cooldown s`: true at most once every `s` seconds while inside.

Generates `static inline bool trigger_<name>[_sfx](Vector2 pos)`. Nothing calls it for
you: game code polls it, typically with the player position, and reacts (spawn a wave,
open a door, end the level).

## Worked example

A 7x5 room split by a wall at `x = 3` with a half-open steel door at `(3, 2)`, a sand
patch, a medikit pickup, a guard template, and a one-shot trigger in front of the door.
It assumes a `level_gen.h` like the fps example's (layers `PICKUP` 1, `ENEMY` 2, ...; callbacks
`pickup_medikit`, `update_mummy`, `init_mummy`, `cleanup_data`; animation `mummy`):

```
// MAP_BUILDER_STATE_BEGIN
// version 4
// size 7 5
// surface floor tx_wal_005
// surface ceil tx_wal_016
// player_pos 1.5 2.5 1 0
// level_suffix 1
// wall 0 0 1 1 tx_brick 0 0 0
// ... (the rest of the border: rows 0 and 4, columns 0 and 6)
// wall 3 1 1 1 tx_brick 0 0 0
// wall 3 2 1 1 tx_steel 0 64 0
// wall 3 3 1 1 tx_brick 0 0 0
// floor 5 2 tx_sand
// entity medikit tx_spr_000 5.5 2.5 -0.5 -0.5 0.25 0 0.4 0x00000002 1 pickup_medikit 0 - - -
// entity guard tx_spr_009 5.5 1.5 0 0 0 0 0.4 0x00000004 0 update_mummy 0 cleanup_data init_mummy mummy
// trigger door rect 0 1 2 1 1 3
// MAP_BUILDER_STATE_END
```

Saved as `room.h`, regen generates among others `load_room(ctx)`,
`trigger_door_room(pos)`, `create_medikit_room_pos(pos, data, init, cleanup)` (only
`update` is assigned) and `create_guard_room_pos(pos, data)` (all three assigned). The
medikit is spawned by `load_room`; the guard is not (`exported 0`), so game code spawns
it, e.g. when `trigger_door_room(ctx->camera.pos)` fires:

```c
yr_create_entity(ctx, create_guard_room(NULL));
```

## What --regen checks

Errors (exit 1, nothing written): unrecognized line, unknown texture, unknown surface or
trigger shape, wall kind out of range, cell before `size` or outside the map, `size` out of
range or missing, invalid `layer`, player outside the map or inside a closed wall,
direction `0 0`, entity outside the map, trigger outside the map or with an empty area.

Warnings (written anyway): the player can walk to a border cell (the map has a hole and
nothing stops the player past the edge), an entity with a non-zero mask inside a closed
wall, an entity `kind` with no `kind_def`, mask bits with no `layer`, an `animation` with
no `anim`.

Regen stops at the first error that makes a line unusable (a cell outside the map, a bad
`size`); fix it and rerun to see what follows.
