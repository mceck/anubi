#define YARI_MAIN
#define YARI_NO_PREFIX
#include <yari.h>
#include <stdio.h>
#include "assets.h"
#include "fonts.h"
#include "level1.h"
#include "level2.h"

#ifdef ESP32
#define TARGET_FPS 30
#else
#define TARGET_FPS 0
#endif

#define PLAYER_NAME "RICK"
#define PLAYER_HP 200
#define PLAYER_ROTATION_SPEED 2.0
#define PLAYER_SPEED 4.0
#define PLAYER_RUN_SPEED 5.5
#define PLAYER_COLLISION_THRESHOLD 0.35f
#define PLAYER_HIT_ANIM_SPEED 0.4f
#define PLAYER_BOB_SPEED 14.0f
#define PLAYER_RUN_BOB_SPEED 20.0f
#define PLAYER_BOB_AMOUNT 0.015f
#define PLAYER_RUN_BOB_AMOUNT 0.025f

#define GUN_SCALE 0.45f
#define KEY_ICON_SIZE 24

#define ANIMATION_SPEED 0.25f

#define ENEMY_SPEED 4.0
#define ENEMY_DAMAGE_COOLDOWN 0.5
#define BOSS_SHOT_COOLDOWN 1.5
#define BOSS_INTRO_TIME 2.0f
#define ANUBI_HP 800
#define PROJECTILE_SPEED 8.0f

#define LINE_TIME 1.5f
#define LINE_SPACING 3

enum {
    GAME_MENU,
    GAME_INTRO,
    GAME_LEVEL1,
    GAME_MENU2,
    GAME_LEVEL2,
    GAME_OVER,
    GAME_WIN
};

typedef struct {
    int tx_id;
    float shot_cd;
    int damage;
    float range;
    Animation fire_anim;
    size_t spread;
    float spread_step;
} GunStat;

typedef struct {
    int id;
    GunStat stat;
    AnimationStack shot_animation;
} GunData;

typedef struct {
    int hp;
    bool has_key;
    GunData gun;
    Timer shot_timer;
    Timer taking_damage;
    float bob_phase;
    float bob_horizon;
} PlayerData;

typedef struct {
    int state;
    int intro_page;
    bool in_arena;
    bool anubi_enraged;
    const char *death_line;
    PlayerData player;
} GameData;

typedef struct {
    int hp;
    Animation hit_anim;
    Animation attack_anim;
    Timer shot_cd;
    int damage;
} EnemyData;

typedef struct {
    Vector2 dir;
    int damage;
} ProjectileData;

typedef struct {
    Timer duration;
    Timer damage_cd;
    int damage_player;
    int damage_enemy;
} ExplosionData;

// A spawnable entity: a level's `create_<name>_levelN_pos` function.
typedef Entity (*Spawner)(Vector2 pos, void *data);

typedef struct {
    Spawner spawn;
    Vector2 pos;
} Spawn;

// A shouted line: top of the screen in small print, or centre screen in big print.
typedef struct {
    const char *text;
    bool big;
    Timer timer;
} Line;

struct v2i {
    int x;
    int y;
};

enum {
    WEP_PATTADA,
    WEP_FIONDA,
    WEP_DOPPIETTA,
    WEP_CROCE,
};
static const GunStat WEAPONS[] = {
    [WEP_PATTADA] = {
        .tx_id     = tx_wep_pattada0,
        .damage    = 30,
        .range     = 1.5,
        .shot_cd   = 0.5,
        .fire_anim = {.frames=(int[]){tx_wep_pattada1, tx_wep_pattada2, tx_wep_pattada3}, .frame_count=3, .duration=ANIMATION_SPEED/3},
    },
    [WEP_FIONDA] = {
        .tx_id     = tx_wep_fionda0,
        .damage    = 35,
        .range     = YR_MAX_RENDER_DIST,
        .shot_cd   = 0.4,
        .fire_anim = {.frames=(int[]){tx_wep_fionda1}, .frame_count=1, .duration=ANIMATION_SPEED},
    },
    [WEP_DOPPIETTA] = {
        .tx_id     = tx_wep_doppietta0,
        .damage    = 15,
        .range     = 6.0,
        .shot_cd   = 0.6,
        .spread    = 5,
        .spread_step = 0.07f,
        .fire_anim = {.frames=(int[]){tx_wep_doppietta1, tx_wep_doppietta2}, .frame_count=2, .duration=ANIMATION_SPEED/3},
    },
    [WEP_CROCE] = {
        .tx_id     = tx_wep_croce0,
        .damage    = 100,
        .range     = 5.0,
        .shot_cd   = 0.8,
        .fire_anim = {.frames=(int[]){tx_wep_croce1}, .frame_count=1, .duration=ANIMATION_SPEED},
    },
};

// ---------------------------------------------------------------- lines

static const char *const KILL_LINES[] = {
    "Porco Anubi!",
    "Dio pecora!",
    "Madonna seadas!",
    "Dio Cane!",
    "Cristo in doppietta!",
    "AJO!!!",
    "Dio cannonau!",
    "Madonna pastora!",
    "Ajo', un altro!",
    "Dio sughero!",
    "Porca la mangiatoia!",
    "Dio nuraghe!",
    "Gesu' bambinello\nsciolto nel mirto!",
    "Dio fionda!",
    "Madonna dell'ovile!",
    "Ti coddiri!",
    "Mischinu!",
};

static const char *const HIT_LINES[] = {
    "Madonna porceddu!",
    "Dio filu 'e ferru!",
    "AJO!",
    "AJOO!",
    "Ti coddiri!",
    "EJA!",
    "Dio cagnaccio!",
};

static const char *const SEADAS_LINES[] = {
    "Seadas! Santo miele!",
    "Madonna che seadas.",
    "Dio pecorino!",
};

static const char *const DEATH_LINES[] = {
    "Sei morto, mischinu.",
    "Ti ha fregato\nuna pecora.",
    "Il dio cane\nringrazia.",
    "Troppo mirto,\npoca mira.",
};

static const char *const INTRO_PAGES[] = {
    "Ti svegli dopo\nil cenone.\nTroppo filu 'e ferru.",
    "Le pecore hanno\ngli occhi rossi.\nBabbo Natale vuole\nmangiarti.",
    "E nella stalla\nc'e' un dio cane.\n\nAjo' " PLAYER_NAME "!",
};

// ---------------------------------------------------------------- waves

static const Spawn WAVE_FIONDA[] = {
    {create_pecora_level1_pos, {15.5f, 28.5f}},
    {create_pecora_level1_pos, {17.5f, 30.5f}},
    {create_pecora_level1_pos, {16.5f, 33.5f}},
    {create_pecora_level1_pos, {14.5f, 36.5f}},
};

static const Spawn WAVE_CAMPAGNA[] = {
    {create_pecora_level1_pos, {30.5f, 25.5f}},
    {create_pecora_level1_pos, {35.5f, 25.5f}},
    {create_pecora_level1_pos, {33.5f, 31.5f}},
    {create_pecora_level1_pos, {36.5f, 34.5f}},
    {create_pecora_level1_pos, {28.5f, 35.5f}},
};

static const Spawn WAVE_VICOLI[] = {
    {create_babbo_level1_pos,  {34.5f,  5.5f}},
    {create_pecora_level1_pos, {34.5f,  8.5f}},
    {create_pecora_level1_pos, {35.5f, 12.5f}},
    {create_babbo_level1_pos,  {29.5f, 11.5f}},
    {create_babbo_level1_pos,  {25.5f,  3.5f}},
};

static const Spawn WAVE_PIAZZA[] = {
    {create_babbo_level1_pos, { 3.5f, 15.5f}},
    {create_babbo_level1_pos, { 5.5f, 20.5f}},
    {create_babbo_level1_pos, {12.5f, 20.5f}},
    {create_babbo_level1_pos, {14.5f, 16.5f}},
    {create_babbo_level1_pos, { 9.5f, 14.5f}},
};

static const Spawn WAVE_ANUBI[] = {
    {create_pecora_level2_pos, { 2.5f,  5.5f}},
    {create_pecora_level2_pos, {18.5f,  5.5f}},
    {create_pecora_level2_pos, { 2.5f, 15.5f}},
    {create_pecora_level2_pos, {18.5f, 15.5f}},
};

int joystick_id;
GameData game = {0};
Line line = {0};
// Boss entrances and Anubis' death: the screen shakes in sepia while it runs.
Timer cutscene = {0};
struct v2i church_door[2] = {{8, 12}, {9, 12}};
Timer church_door_anim = {0};

void say(const char *text, bool big) {
    line = (Line){.text = text, .big = big, .timer = timer_start(big ? BOSS_INTRO_TIME : LINE_TIME)};
}

// Shouts a random line from `pool`, unless something is already being said.
void shout(const char *const *pool, size_t count) {
    if (timer_is_done(&line.timer)) say(pool[rand() % count], false);
}
#define SHOUT(pool) shout(pool, ARRAY_LEN(pool))

void spawn_wave(Context *ctx, const Spawn *wave, size_t count) {
    for (size_t i = 0; i < count; i++) {
        create_entity(ctx, wave[i].spawn(wave[i].pos, NULL));
    }
}
#define SPAWN_WAVE(ctx, wave) spawn_wave(ctx, wave, ARRAY_LEN(wave))

// dist is 0 until the entity's first frame is drawn.
bool touching_player(const Entity *self) {
    return self->dist > 0 && self->dist < PLAYER_COLLISION_THRESHOLD + self->collision_threshold;
}

void damage_player(int damage) {
    game.player.hp -= damage;
    game.player.taking_damage = timer_start(PLAYER_HIT_ANIM_SPEED);
    if (rand() % 3 == 0) SHOUT(HIT_LINES);
}

void set_gun(int gun_id) {
    game.player.gun.shot_animation.length = 0;
    game.player.gun.id = gun_id;
    game.player.gun.stat = WEAPONS[gun_id];
}

// ---------------------------------------------------------------- pickups

void pickup_gun(Context *ctx, size_t index, int gun_id, const char *text) {
    set_gun(gun_id);
    say(text, false);
    remove_entity(ctx, index);
}

void pickup_fionda(YrContext *ctx, YrEntity *self, size_t index) {
    if (!touching_player(self)) return;
    pickup_gun(ctx, index, WEP_FIONDA, "Fionda col rosario!\nSpara Madonnine.");
    SPAWN_WAVE(ctx, WAVE_FIONDA);
}

void pickup_doppietta(YrContext *ctx, YrEntity *self, size_t index) {
    if (!touching_player(self)) return;
    pickup_gun(ctx, index, WEP_DOPPIETTA, "La doppietta di nonno.\nDio cinghiale!");
    SPAWN_WAVE(ctx, WAVE_VICOLI);
}

void pickup_croce(YrContext *ctx, YrEntity *self, size_t index) {
    if (!touching_player(self)) return;
    pickup_gun(ctx, index, WEP_CROCE, "Crocifisso laser!\nDio cane, che roba.");
}

void pickup_chiave(YrContext *ctx, YrEntity *self, size_t index) {
    if (!touching_player(self)) return;
    game.player.has_key = true;
    say("La chiave del\ntabernacolo. Eja!", false);
    remove_entity(ctx, index);
}

void pickup_seadas(YrContext *ctx, YrEntity *self, size_t index) {
    if (!touching_player(self)) return;
    game.player.hp += 50;
    say(SEADAS_LINES[rand() % ARRAY_LEN(SEADAS_LINES)], false);
    remove_entity(ctx, index);
}

void trigger_win(YrContext *ctx, YrEntity *self, size_t index) {
    (void)ctx;
    (void)index;
    if (touching_player(self)) game.state = GAME_WIN;
}

void trigger_end(YrContext *ctx, YrEntity *self, size_t index) {
    (void)ctx;
    (void)index;
    if (!touching_player(self)) return;
    if (game.player.has_key) {
        game.state = GAME_MENU2;
    } else {
        say("Serve la chiave\ndel tabernacolo!", false);
    }
}

// ---------------------------------------------------------------- enemies

void init_stats(YrEntity *self, EnemyData stats) {
    EnemyData *data = malloc(sizeof(*data));
    *data = stats;
    self->entity_data = data;
}

void init_pecora(YrEntity *self, void *data) {
    (void)data;
    init_stats(self, (EnemyData){.hp = 60, .damage = 5, .hit_anim = PECORA_HIT_ANIM, .attack_anim = PECORA_ATTACK_ANIM});
}

void init_babbo(YrEntity *self, void *data) {
    (void)data;
    init_stats(self, (EnemyData){.hp = 100, .damage = 8, .hit_anim = BABBO_HIT_ANIM, .attack_anim = BABBO_ATTACK_ANIM});
}

void init_parroco(YrEntity *self, void *data) {
    (void)data;
    init_stats(self, (EnemyData){.hp = 300, .damage = 12, .hit_anim = PARROCO_HIT_ANIM, .attack_anim = PARROCO_ATTACK_ANIM});
    cutscene = timer_start(BOSS_INTRO_TIME);
    say("PENTITI,\nFIGLIOLO!", true);
}

void init_anubi(YrEntity *self, void *data) {
    (void)data;
    init_stats(self, (EnemyData){.hp = ANUBI_HP, .damage = 12, .hit_anim = ANUBI_HIT_ANIM, .attack_anim = ANUBI_ATTACK_ANIM});
    cutscene = timer_start(BOSS_INTRO_TIME);
    say("SONO ANUBI,\nIL DIO CANE!", true);
}

// A boss' death throes, on an entity with no collision: the screen shakes while it says its
// last words, and its update goes on once the animation is over.
void start_death(YrEntity *self, YrAnimation anim, const char *last_words) {
    start_animation_once(&self->animation, anim);
    cutscene = timer_start(anim.duration * anim.frame_count);
    say(last_words, true);
}

bool dying(const YrEntity *self) {
    return self->animation.length > 0;
}

void init_parroco_morte(YrEntity *self, void *data) {
    (void)data;
    start_death(self, PARROCO_MORTE_ANIM, "IL DIO CANE\nTI ASPETTA\nNELLA STALLA!");
}

// The body stays where it fell, the key and the crucifix appear.
void update_parroco_morte(YrContext *ctx, YrEntity *self, size_t index) {
    (void)index;
    if (dying(self)) return;
    self->update = NULL;
    say("Amen, Dio prete!", false);
    create_entity(ctx, create_chiave_level1(NULL, NULL, NULL));
    create_entity(ctx, create_croce_level1(NULL, NULL, NULL));
}

void init_anubi_morte(YrEntity *self, void *data) {
    (void)data;
    start_death(self, ANUBI_MORTE_ANIM, "AUUUUUH...\nA PASQUA\nRISORGO!");
}

// A door opens on Anubis' ashes.
void update_anubi_morte(YrContext *ctx, YrEntity *self, size_t index) {
    if (dying(self)) return;
    Vector2 pos = self->pos;
    remove_entity(ctx, index);
    create_entity(ctx, create_portale_level2_pos(pos, NULL, NULL, NULL));
    say("Dalle ceneri,\nuna porta. Ajo'!", false);
}

void init_explosion(YrEntity *self, void *data) {
    (void)data;
    ExplosionData *ed = calloc(1, sizeof(*ed));
    ed->duration = timer_start(1.5f);
    ed->damage_player = 10;
    ed->damage_enemy = 30;
    self->entity_data = ed;
}

void init_projectile(YrEntity *self, void *data) {
    ProjectileData *pj = malloc(sizeof(*pj));
    *pj = *(ProjectileData *)data;
    self->entity_data = pj;
}

void update_enemy(YrContext *ctx, YrEntity *self, size_t index) {
    EnemyData *data = (EnemyData *)self->entity_data;
    if (data->hp <= 0) {
        remove_entity(ctx, index);
        SHOUT(KILL_LINES);
        return;
    }

    float contact = PLAYER_COLLISION_THRESHOLD + self->collision_threshold * 2;

    if (self->dist > 0 && contact > self->dist) {
        if (timer_loop(&data->shot_cd, ENEMY_DAMAGE_COOLDOWN)) {
            damage_player(data->damage);
            start_animation_once(&self->animation, data->attack_anim);
        }
        return;
    }

    Vector2 dir = Vector2Normalize(Vector2Subtract(ctx->camera.pos, self->pos));
    Vector2 target = Vector2Add(self->pos, Vector2Scale(dir, ENEMY_SPEED * get_frame_time()));
    self->pos = slide_collision_out_radius(ctx, self->pos, target, NULL, self->collision_threshold, YR_CMSK_WALL | YR_CMSK_ENEMY, .5f);
}

// Sways, shoots `projectile`s at the player; returns false once the boss is dead and gone.
// Spawning may move entities in memory, so `self` must not be used after this returns.
bool update_boss(YrContext *ctx, YrEntity *self, size_t index, float cooldown, Spawner projectile) {
    EnemyData *data = (EnemyData *)self->entity_data;
    if (data->hp <= 0) {
        remove_entity(ctx, index);
        return false;
    }

    self->pos.x += sinf(get_time() * 2.0f) * 0.5f * get_frame_time();

    if (timer_loop(&data->shot_cd, cooldown)) {
        Vector2 dir = Vector2Normalize(Vector2Subtract(ctx->camera.pos, self->pos));
        ProjectileData pd = {.dir = dir, .damage = data->damage};
        start_animation_once(&self->animation, data->attack_anim);
        create_entity_ex(ctx, projectile(Vector2Add(self->pos, Vector2Scale(dir, 0.1f)), NULL), &pd);
    }
    return true;
}

void update_parroco(YrContext *ctx, YrEntity *self, size_t index) {
    Vector2 pos = self->pos;
    if (update_boss(ctx, self, index, BOSS_SHOT_COOLDOWN, create_ostia_level1_pos)) return;
    create_entity(ctx, create_parroco_morte_level1_pos(pos, NULL, NULL));
}

void update_anubi(YrContext *ctx, YrEntity *self, size_t index) {
    Vector2 pos = self->pos;
    bool enraged = ((EnemyData *)self->entity_data)->hp <= ANUBI_HP / 2;
    float cooldown = enraged ? BOSS_SHOT_COOLDOWN * 2 / 3 : BOSS_SHOT_COOLDOWN;
    if (!update_boss(ctx, self, index, cooldown, create_stella_level2_pos)) {
        create_entity(ctx, create_anubi_morte_level2_pos(pos, NULL, NULL));
        return;
    }
    if (enraged && !game.anubi_enraged) {
        game.anubi_enraged = true;
        say("PECORE,\nA ME!", true);
        SPAWN_WAVE(ctx, WAVE_ANUBI);
    }
}

void update_projectile(YrContext *ctx, YrEntity *self, size_t index) {
    ProjectileData *p = (ProjectileData *)self->entity_data;
    if (touching_player(self)) {
        damage_player(p->damage);
        remove_entity(ctx, index);
        return;
    }
    self->pos = Vector2Add(self->pos, Vector2Scale(p->dir, PROJECTILE_SPEED * get_frame_time()));
    CollisionInfo hit = check_collision(ctx, self->pos, self->collision_threshold, YR_CMSK_WALL);
    if (hit.type == YR_COLLISION_WALL) {
        remove_entity(ctx, index);
    }
}

void update_explosion(YrContext *ctx, YrEntity *self, size_t index) {
    const float explosion_radius = 3.0f;
    ExplosionData *bomb = (ExplosionData *)self->entity_data;
    if (timer_is_done(&bomb->duration)) {
        remove_entity(ctx, index);
        return;
    }
    self->hscale += get_frame_time();
    bool in_player_range = self->dist > 0 && self->dist < PLAYER_COLLISION_THRESHOLD + explosion_radius;

    // damage
    if (!timer_loop(&bomb->damage_cd, 0.4f)) return;

    if (in_player_range) {
        damage_player(bomb->damage_player);
    }

    CollisionInfo hit[10];
    size_t cn = check_mult_collisions(ctx, self->pos, explosion_radius, YR_CMSK_ENEMY, hit, ARRAY_LEN(hit));
    size_t to_delete[10];
    int di = 0;
    for (size_t i = 0; i < cn; i++) {
        if (!hit[i].entity) continue;
        if (!hit[i].entity->entity_data) {
            to_delete[di++] = hit[i].entity_index;
            continue;
        }
        YrEntity *e = hit[i].entity;
        EnemyData *data = (EnemyData *)e->entity_data;
        data->hp -= bomb->damage_enemy;
        start_animation_once(&e->animation, data->hit_anim);
    }
    for (int i=0; i<di; i++) {
        remove_entity(ctx, to_delete[i]);
    }
}

void cleanup_data(Entity *e) {
    free(e->entity_data);
}

// ---------------------------------------------------------------- level events

void level1_triggers(Context *ctx) {
    Vector2 player_pos = ctx->camera.pos;

    if (trigger_second_wave_level1(player_pos)) {
        SPAWN_WAVE(ctx, WAVE_CAMPAGNA);
    }
    if (trigger_fourth_wave_level1(player_pos)) {
        SPAWN_WAVE(ctx, WAVE_PIAZZA);
    }
    if (trigger_parroco_level1(player_pos)) {
        create_entity(ctx, create_parroco_level1(NULL));
        church_door_anim = timer_start(0);
    }

    if (timer_is_started(&church_door_anim) && church_door_anim.count < 128 && timer_loop(&church_door_anim, 0.01f)) {
        int d1 = church_door[0].y * ctx->map.cols + church_door[0].x;
        int d2 = church_door[1].y * ctx->map.cols + church_door[1].x;
        ctx->map.walls[d1].slide_x = -church_door_anim.count;
        ctx->map.walls[d2].slide_x = church_door_anim.count;
    }
}

// ---------------------------------------------------------------- player

void move_player(Context *ctx) {
    Camera *p = &ctx->camera;
    float joy_x = esp_joystick_get_axis(joystick_id, YR_X_AXIS);
    float joy_y = esp_joystick_get_axis(joystick_id, YR_Y_AXIS);

    if (is_key_down(YR_KEY_A) || joy_x < -0.15f) {
        p->dir = rotate(p->dir, YR_COUNTERCLOCKWISE, PLAYER_ROTATION_SPEED);
    }
    if (is_key_down(YR_KEY_D) || joy_x > 0.15f) {
        p->dir = rotate(p->dir, YR_CLOCKWISE, PLAYER_ROTATION_SPEED);
    }

    Vector2 target = p->pos;
    bool is_moving = false;
    bool is_running = is_key_down(YR_KEY_R) || is_key_down(YR_KEY_LEFT_SHIFT);
    float speed = is_running ? PLAYER_RUN_SPEED : PLAYER_SPEED;
    if (is_key_down(YR_KEY_W) || joy_y > 0.15f) {
        is_moving = true;
        target = move(target, p->dir, YR_FORWARD, speed);
    }
    if (is_key_down(YR_KEY_S) || joy_y < -0.15f) {
        is_moving = true;
        target = move(target, p->dir, YR_BACK, speed);
    }
    if (is_key_down(YR_KEY_E)) {
        is_moving = true;
        target = move(target, p->dir, YR_RIGHT, speed);
    }
    if (is_key_down(YR_KEY_Q)) {
        is_moving = true;
        target = move(target, p->dir, YR_LEFT, speed);
    }

    CollisionInfo hit;
    p->pos = slide_collision(ctx, p->pos, target, &hit, PLAYER_COLLISION_THRESHOLD, YR_CMSK_PLAYER);

    if (is_moving) {
        game.player.bob_phase += get_frame_time() * (is_running ? PLAYER_RUN_BOB_SPEED : PLAYER_BOB_SPEED);
        game.player.bob_horizon = sinf(game.player.bob_phase) * (is_running ? PLAYER_RUN_BOB_AMOUNT : PLAYER_BOB_AMOUNT);
    } else {
        game.player.bob_phase = 0.0f;
        game.player.bob_horizon = Lerp(game.player.bob_horizon, 0.0f, get_frame_time() * 10.0f);
    }
}

// Props that shatter in place when shot: the animation's last frame stays as the wreck, which nothing collides with.
static const YrAnimation *const BREAK_ANIMS[] = {
    [YR_KIND_DAMIGIANA] = &DAMIGIANA_ROTTA_ANIM,
    [YR_KIND_ALBERO] = &ALBERO_ROTTO_ANIM,
    [YR_KIND_MANGIATOIA] = &MANGIATOIA_ROTTA_ANIM,
    [YR_KIND_SUGHERA] = &SUGHERA_ROTTA_ANIM,
    [YR_KIND_FICO] = &FICO_ROTTO_ANIM,
    [YR_KIND_PECORA_MORTA] = &PECORA_MORTA_ROTTA_ANIM,
    [YR_KIND_STATUINA] = &STATUINA_ROTTA_ANIM,
    [YR_KIND_FUOCO] = &FUOCO_SPENTO_ANIM,
};

void spawn_explosion(Context *ctx, Vector2 pos) {
    create_entity(ctx, create_esplosione_level1_pos(pos, NULL));
}

void fire_default(Context *ctx, const GunStat gun, Vector2 dir) {
    CollisionInfo hit = check_ray_collision(ctx, ctx->camera.pos, dir, gun.range, YR_CMSK_ENEMY | YR_CMSK_DECORATION | YR_CMSK_WALL);
    if (hit.type != YR_COLLISION_ENTITY) return;

    if (hit.entity->kind == YR_KIND_EXPLOSIVE) {
        spawn_explosion(ctx, hit.entity->pos);
        remove_entity(ctx, hit.entity_index);
        return;
    }

    const YrAnimation *shatter = hit.entity->kind < (int)ARRAY_LEN(BREAK_ANIMS) ? BREAK_ANIMS[hit.entity->kind] : NULL;
    if (shatter) {
        hit.entity->collision_mask = 0;
        hit.entity->animation.length = 0; // drop the idle loop, or it would come back after the wreck
        start_animation_once(&hit.entity->animation, *shatter);
        return;
    }

    if (hit.entity->entity_data == NULL) {
        remove_entity(ctx, hit.entity_index);
        return;
    }

    EnemyData *data = (EnemyData *)hit.entity->entity_data;
    data->hp -= gun.damage;
    start_animation_once(&hit.entity->animation, data->hit_anim);
}

void fire_gun(Context *ctx, const GunStat gun) {
    size_t len = gun.spread;
    if(len==0) len = 1;
    size_t hlen = len/2;
    float spread[len];
    memset(spread, 0, len*sizeof(*spread));
    for(size_t i=0;i<hlen; i++) {
        spread[i] = -gun.spread_step*(hlen-i);
        spread[len-1-i] = gun.spread_step*(hlen-i);
    }
    for(size_t i=0;i<ARRAY_LEN(spread); i++) {
        fire_default(ctx, gun, Vector2Rotate(ctx->camera.dir, spread[i]));
    }
}

void shoot_gun(Context *ctx) {
    if (!timer_is_done(&game.player.shot_timer)) return;

    GunData *gun = &game.player.gun;
    game.player.shot_timer = timer_start(gun->stat.shot_cd);
    start_animation_once(&gun->shot_animation, gun->stat.fire_anim);

    fire_gun(ctx, gun->stat);
}

// ---------------------------------------------------------------- drawing

// Draws '\n'-separated lines centred horizontally, the first one `y` pixels from the top.
void draw_lines(const char *text, const yr_font_t *font, yr_pixel_t color, int y) {
    char buf[32];
    for (const char *s = text; *s; ) {
        size_t n = strcspn(s, "\n");
        snprintf(buf, sizeof(buf), "%.*s", (int)n, s);
        draw_text_ex(buf, font, color, .align=YR_LAY_CT, .y=y);
        y += font->size + LINE_SPACING;
        s += n + (s[n] == '\n');
    }
}

int count_lines(const char *text) {
    int n = 1;
    for (; *text; text++) n += *text == '\n';
    return n;
}

void draw_said_line(void) {
    if (timer_is_done(&line.timer)) return;
    if (line.big) {
        const yr_font_t *font = fonts[YR_FONT_MD];
        int height = count_lines(line.text) * (font->size + LINE_SPACING) - LINE_SPACING;
        draw_lines(line.text, font, YR_RED, (screen_height() - height) / 2 - font->size);
    } else {
        draw_lines(line.text, fonts[YR_FONT_SM], YR_YELLOW, 14);
    }
}

void draw_hud(Context *ctx) {
    char hp_text[32];
    snprintf(hp_text, sizeof(hp_text), PLAYER_NAME " %d", game.player.hp);
    draw_text_ex(hp_text, fonts[YR_FONT_SM], YR_GREEN, .align=YR_LAY_TL, .x=4, .y=2);

    int gun_asset_id = get_animation_texture(&game.player.gun.shot_animation);
    if (gun_asset_id < 0) gun_asset_id = game.player.gun.stat.tx_id;
    draw_texture_ex(assets_map[gun_asset_id], 64, 128, .align=YR_LAY_CB, .height=ctx->screen_height * GUN_SCALE);

    if (game.player.has_key) {
        draw_texture_ex(assets_map[tx_chiave], 64, 64, .align=YR_LAY_BL, .width=KEY_ICON_SIZE, .height=KEY_ICON_SIZE);
    }
    draw_said_line();
}

static inline void sepia_filter(int x, int y, yr_pixel_t *color, void *user_data) {
    (void)x;
    (void)y;
    (void)user_data;
#ifdef YR_RGB565
    int r = (*color >> 11) & 0x1F;
    int g = (*color >> 6) & 0x1F; // top 5 bits of green, same scale as r/b
    int b = (*color) & 0x1F;

    int nr = (101 * r + 197 * g + 48 * b) >> 8;
    int ng = (89 * r + 176 * g + 43 * b) >> 7; // back to 6-bit scale
    int nb = (70 * r + 137 * g + 34 * b) >> 8;
    if (nr > 31) nr = 31;
    if (ng > 63) ng = 63;
    if (nb > 31) nb = 31;
    *color = (yr_pixel_t)((nr << 11) | (ng << 5) | nb);
#else
    int r = (*color >> 24) & 0xFF;
    int g = (*color >> 16) & 0xFF;
    int b = (*color >> 8) & 0xFF;

    int nr = (101 * r + 197 * g + 48 * b) >> 8;
    int ng = (89 * r + 176 * g + 43 * b) >> 8;
    int nb = (70 * r + 137 * g + 34 * b) >> 8;
    if (nr > 255) nr = 255;
    if (ng > 255) ng = 255;
    if (nb > 255) nb = 255;
    *color = ((yr_pixel_t)nr << 24) | ((yr_pixel_t)ng << 16) | ((yr_pixel_t)nb << 8) | 0xFF;
#endif
}

static inline void red_vignette_filter(int x, int y, yr_pixel_t *color, void *user_data) {
    (void)user_data;

    int half_w = screen_width() / 2;
    int half_h = screen_height() / 2;
    int inv_w = (256 * 65536) / half_w;
    int inv_h = (256 * 65536) / half_h;

    int dx = ((x - half_w) * inv_w) >> 16;
    int dy = ((y - half_h) * inv_h) >> 16;
    int dist2 = (dx * dx + dy * dy) >> 8;

    int t = dist2 - 64;
    if (t < 0) t = 0;
    t >>= 1;
    if (t > 256) t = 256;

    int smooth = (t * t * (768 - 2 * t)) >> 16;
    int vignette = (smooth * 256) >> 8;

#ifdef YR_RGB565
    int r = (*color >> 11) & 0x1F;
    int g = (*color >> 5) & 0x3F;
    int b = (*color) & 0x1F;

    int nr = r + (((12 - r) * vignette) >> 8);
    int ng = (g * (256 - vignette)) >> 8;
    int nb = (b * (256 - vignette)) >> 8;
    if (nr < 0) nr = 0;
    if (nr > 31) nr = 31;
    if (ng > 63) ng = 63;
    if (nb > 31) nb = 31;
    *color = (yr_pixel_t)((nr << 11) | (ng << 5) | nb);
#else
    int r = (*color >> 24) & 0xFF;
    int g = (*color >> 16) & 0xFF;
    int b = (*color >> 8) & 0xFF;

    int nr = r + (((100 - r) * vignette) >> 8);
    int ng = (g * (256 - vignette)) >> 8;
    int nb = (b * (256 - vignette)) >> 8;
    if (nr < 0) nr = 0;
    if (nr > 255) nr = 255;
    if (ng > 255) ng = 255;
    if (nb > 255) nb = 255;
    *color = ((yr_pixel_t)nr << 24) | ((yr_pixel_t)ng << 16) | ((yr_pixel_t)nb << 8) | 0xFF;
#endif
}

void apply_screen_effects(Context *ctx) {
    if (!timer_is_done(&game.player.taking_damage)) {
        apply_color_filter(red_vignette_filter, NULL);
    }
    if (timer_is_started(&cutscene) && !timer_is_done(&cutscene)) {
        ctx->camera.horizon = sinf(get_time() * 100.0f) * 0.05f;
        apply_color_filter(sepia_filter, NULL);
    } else {
        ctx->camera.horizon = game.player.bob_horizon;
    }
}

// Full-screen text page: a red title, white body below it, yellow prompt at the bottom.
void draw_screen(const char *title, const yr_font_t *title_font, const char *body, const char *prompt) {
    clear_screen(YR_BLACK);
    if (title) draw_lines(title, title_font, YR_RED, 10);
    draw_lines(body, fonts[YR_FONT_SM], YR_WHITE, title ? 56 : 20);
    draw_text_ex(prompt, fonts[YR_FONT_SM], YR_YELLOW, .align=YR_LAY_CB, .y=-6);
}

#define SPLASH_GOLD YR_COLOR(0.94f, 0.75f, 0.17f)
#define SPLASH_SHADOW YR_COLOR(0.53f, 0.08f, 0.11f)
#define SPLASH_BOX YR_COLOR(0.16f, 0.14f, 0.12f)
#define SPLASH_GROUND 122
#define SPLASH_PROMPT "PREMI FUOCO"

// The title screen cast: each sprite stands on the ground centred on `x`, looping its animation
// `phase` frames ahead so twins don't move in lockstep.
typedef struct {
    const YrAnimation *anim;
    int x, size, phase;
} SplashSprite;

static const SplashSprite SPLASH_CAST[] = {
    {&ALBERO_ANIM, 24, 32, 0}, {&PECORA_ANIM, 50, 32, 0}, {&FUOCO_ANIM, 75, 32, 0},
    {&ANUBI_ANIM, 120, 64, 0},
    {&FUOCO_ANIM, 165, 32, 1}, {&BABBO_ANIM, 190, 32, 1}, {&PECORA_ANIM, 216, 32, 1},
};

int animation_frame(const YrAnimation *anim, int phase) {
    return anim->frames[((int)(get_time() / anim->duration) + phase) % anim->frame_count];
}

// The scene is laid out on the 240x136 splash image and stretched to fill the screen; the cast
// keeps its proportions, sized by the horizontal stretch.
void draw_splash(void) {
    float sx = screen_width() / 240.0f, sy = screen_height() / 136.0f;
    draw_texture_ex(assets_map[tx_splash], 240, 136, .width=screen_width(), .height=screen_height());
    for (size_t i = 0; i < ARRAY_LEN(SPLASH_CAST); i++) {
        const SplashSprite *s = &SPLASH_CAST[i];
        int size = s->size * sx;
        draw_texture_ex(assets_map[animation_frame(s->anim, s->phase)], 64, 64,
                        .x=s->x * sx - size / 2, .y=SPLASH_GROUND * sy - size, .width=size, .height=size);
    }

    // YR_LAY_CT halves the x offset: .x=4 shifts the shadow 2px right.
    draw_text_ex("ANUBI", fonts[YR_FONT_LG], SPLASH_SHADOW, .align=YR_LAY_CT, .x=4, .y=8);
    draw_text_ex("ANUBI", fonts[YR_FONT_LG], SPLASH_GOLD, .align=YR_LAY_CT, .y=6);
    draw_text_ex("IL DIO CANE", fonts[YR_FONT_SM], YR_WHITE, .align=YR_LAY_CT, .y=40);

    if ((int)(get_time() * 2) % 2) return; // blink the prompt
    int w = get_text_length(SPLASH_PROMPT, 0, fonts[YR_FONT_SM]) + 8;
    draw_rectangle((screen_width() - w) / 2, SPLASH_GROUND + 1, w, 13, SPLASH_BOX);
    draw_text_ex(SPLASH_PROMPT, fonts[YR_FONT_SM], SPLASH_GOLD, .align=YR_LAY_CT, .y=SPLASH_GROUND + 3);
}

// ---------------------------------------------------------------- game flow

void reset_player(void) {
    game.player.hp = PLAYER_HP;
    game.player.taking_damage = (Timer){0};
    game.player.bob_phase = 0.0f;
    game.player.bob_horizon = 0.0f;
    line = (Line){0};
    cutscene = (Timer){0};
}

void start_level1(Context *ctx) {
    reset_player();
    game.player.has_key = false;
    da_free(&game.player.gun.shot_animation);
    set_gun(WEP_PATTADA);
    church_door_anim = (Timer){0};
    game.in_arena = false;
    clear_entities(ctx);
    load_level1(ctx);
    game.state = GAME_LEVEL1;
}

// The arena is the checkpoint: it always restarts with full HP and the gun RICK has.
void start_arena(Context *ctx) {
    reset_player();
    set_gun(game.player.gun.id);
    game.in_arena = true;
    game.anubi_enraged = false;
    clear_entities(ctx);
    load_level2(ctx);
    create_entity(ctx, create_anubi_level2(NULL));
    game.state = GAME_LEVEL2;
}

void play(Context *ctx) {
    move_player(ctx);
    draw_game(ctx);
    if (game.state == GAME_LEVEL1) level1_triggers(ctx);

    if (is_key_down(YR_KEY_SPACE)) {
        shoot_gun(ctx);
    }
    if (game.player.hp <= 0) {
        game.state = GAME_OVER;
        game.death_line = DEATH_LINES[rand() % ARRAY_LEN(DEATH_LINES)];
    }
    apply_screen_effects(ctx);
    draw_hud(ctx);
}

// Main game functions
void yr_init_game(Context *ctx) {
    ctx->target_fps = TARGET_FPS;
    ctx->screen_width = 800;
    ctx->screen_height = 600;

    joystick_id = esp_joystick_init(32, 36);
    esp_key_init(25, YR_KEY_Q);
    esp_key_init(2, YR_KEY_E);
    esp_key_init(15, YR_KEY_R);
    esp_key_init(26, YR_KEY_SPACE);

    game.state = GAME_MENU;
}

void yr_update_game(Context *ctx) {
    switch (game.state) {
    case GAME_MENU: {
        draw_splash();
        if (is_key_pressed(YR_KEY_SPACE)) {
            game.intro_page = 0;
            game.state = GAME_INTRO;
        }
    } break;
    case GAME_INTRO: {
        draw_screen(NULL, NULL, INTRO_PAGES[game.intro_page], "Premi FUOCO");
        if (is_key_pressed(YR_KEY_SPACE) && ++game.intro_page == ARRAY_LEN(INTRO_PAGES)) {
            start_level1(ctx);
        }
    } break;
    case GAME_MENU2: {
        draw_screen("STALLA", fonts[YR_FONT_LG], "di Anubi,\nil dio cane", "Premi FUOCO");
        if (is_key_pressed(YR_KEY_SPACE)) {
            start_arena(ctx);
        }
    } break;
    case GAME_LEVEL1:
    case GAME_LEVEL2: {
        play(ctx);
    } break;
    case GAME_WIN: {
        draw_screen("BUON NATALE\n" PLAYER_NAME "!", fonts[YR_FONT_MD], "Anubi e' morto.\nIl Natale e' salvo.\nForse.", "Premi R");
        if (is_key_pressed(YR_KEY_R)) {
            game.state = GAME_MENU;
        }
    } break;
    case GAME_OVER: {
        draw_screen("MORTO", fonts[YR_FONT_LG], game.death_line, game.in_arena ? "R: torna nella stalla" : "Premi R");
        if (is_key_pressed(YR_KEY_R)) {
            if (game.in_arena) start_arena(ctx);
            else game.state = GAME_MENU;
        }
    } break;
    }
}
