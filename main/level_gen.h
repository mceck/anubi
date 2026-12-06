// File generated automatically by map_builder.c. DO NOT EDIT.
// MAP_BUILDER_STATE_BEGIN
// version 4
// player_collision 0.150000006 0xFFFFFFCD
// layer PICKUP 1
// layer ENEMY 2
// layer DECORATION 3
// layer PROJECTILE 4
// init_fn init_pecora
// init_fn init_babbo
// init_fn init_parroco
// init_fn init_anubi
// init_fn init_projectile
// init_fn init_explosion
// init_fn init_anubi_morte
// init_fn init_parroco_morte
// update_fn pickup_fionda
// update_fn pickup_doppietta
// update_fn pickup_croce
// update_fn pickup_chiave
// update_fn pickup_seadas
// update_fn trigger_end
// update_fn update_enemy
// update_fn update_parroco
// update_fn update_anubi
// update_fn update_projectile
// update_fn update_explosion
// update_fn update_anubi_morte
// update_fn update_parroco_morte
// update_fn trigger_win
// cleanup_fn cleanup_data
// kind_def EXPLOSIVE 1
// kind_def DAMIGIANA 2
// kind_def ALBERO 3
// kind_def MANGIATOIA 4
// kind_def SUGHERA 5
// kind_def FICO 6
// kind_def PECORA_MORTA 7
// kind_def STATUINA 8
// kind_def FUOCO 9
// anim pecora 0.25 2 tx_pec_0 tx_pec_1
// anim pecora_attack 0.25 2 tx_pec_atk tx_pec_0
// anim pecora_hit 0.25 2 tx_pec_hit tx_pec_0
// anim babbo 0.25 2 tx_bab_0 tx_bab_1
// anim babbo_attack 0.25 2 tx_bab_atk tx_bab_0
// anim babbo_hit 0.25 2 tx_bab_hit tx_bab_0
// anim parroco 0.25 2 tx_par_0 tx_par_1
// anim parroco_attack 0.25 2 tx_par_atk tx_par_0
// anim parroco_hit 0.25 2 tx_par_hit tx_par_0
// anim anubi 0.25 2 tx_anu_0 tx_anu_1
// anim anubi_attack 0.25 2 tx_anu_atk tx_anu_0
// anim anubi_hit 0.25 2 tx_anu_hit tx_anu_0
// anim albero 0.400000006 3 tx_alb_0 tx_alb_1 tx_alb_2
// anim fuoco 0.150000006 3 tx_fuo_0 tx_fuo_1 tx_fuo_2
// anim esplosione 0.200000003 2 tx_exp_0 tx_exp_1
// anim damigiana_rotta 0.200000003 2 tx_dam_rot_0 tx_dam_rot_1
// anim albero_rotto 0.200000003 2 tx_alb_rot_0 tx_alb_rot_1
// anim mangiatoia_rotta 0.200000003 2 tx_man_rot_0 tx_man_rot_1
// anim sughera_rotta 0.200000003 2 tx_sug_rot_0 tx_sug_rot_1
// anim fico_rotto 0.200000003 2 tx_fic_rot_0 tx_fic_rot_1
// anim pecora_morta_rotta 0.200000003 2 tx_pem_rot_0 tx_pem_rot_1
// anim statuina_rotta 0.200000003 2 tx_sta_rot_0 tx_sta_rot_1
// anim fuoco_spento 0.200000003 2 tx_fuo_rot_0 tx_fuo_rot_1
// anim anubi_morte 0.300000012 7 tx_anu_die_0 tx_anu_die_1 tx_anu_die_2 tx_anu_die_3 tx_anu_die_4 tx_anu_die_5 tx_anu_die_6
// anim portale 0.150000006 3 tx_por_0 tx_por_1 tx_por_2
// anim parroco_morte 0.300000012 6 tx_par_die_0 tx_par_die_1 tx_par_die_2 tx_par_die_3 tx_par_die_4 tx_par_die_5
// MAP_BUILDER_STATE_END

#ifndef YR_LEVEL_GEN_H
#define YR_LEVEL_GEN_H

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include <yari.h>
#include "assets.h"

#define YR_CMSK_PICKUP (1u << 1)
#define YR_CMSK_ENEMY (1u << 2)
#define YR_CMSK_DECORATION (1u << 3)
#define YR_CMSK_PROJECTILE (1u << 4)
#define YR_CMSK_PLAYER (YR_CMSK_ALL & ~YR_CMSK_PICKUP & ~YR_CMSK_PROJECTILE)

#define YR_KIND_DEFAULT 0
#define YR_KIND_EXPLOSIVE 1
#define YR_KIND_DAMIGIANA 2
#define YR_KIND_ALBERO 3
#define YR_KIND_MANGIATOIA 4
#define YR_KIND_SUGHERA 5
#define YR_KIND_FICO 6
#define YR_KIND_PECORA_MORTA 7
#define YR_KIND_STATUINA 8
#define YR_KIND_FUOCO 9

#define YR_PLAYER_COLLISION_THRESHOLD 0.150000

void init_pecora(YrEntity *self, void *data);
void init_babbo(YrEntity *self, void *data);
void init_parroco(YrEntity *self, void *data);
void init_anubi(YrEntity *self, void *data);
void init_projectile(YrEntity *self, void *data);
void init_explosion(YrEntity *self, void *data);
void init_anubi_morte(YrEntity *self, void *data);
void init_parroco_morte(YrEntity *self, void *data);

void pickup_fionda(YrContext *ctx, YrEntity *self, size_t index);
void pickup_doppietta(YrContext *ctx, YrEntity *self, size_t index);
void pickup_croce(YrContext *ctx, YrEntity *self, size_t index);
void pickup_chiave(YrContext *ctx, YrEntity *self, size_t index);
void pickup_seadas(YrContext *ctx, YrEntity *self, size_t index);
void trigger_end(YrContext *ctx, YrEntity *self, size_t index);
void update_enemy(YrContext *ctx, YrEntity *self, size_t index);
void update_parroco(YrContext *ctx, YrEntity *self, size_t index);
void update_anubi(YrContext *ctx, YrEntity *self, size_t index);
void update_projectile(YrContext *ctx, YrEntity *self, size_t index);
void update_explosion(YrContext *ctx, YrEntity *self, size_t index);
void update_anubi_morte(YrContext *ctx, YrEntity *self, size_t index);
void update_parroco_morte(YrContext *ctx, YrEntity *self, size_t index);
void trigger_win(YrContext *ctx, YrEntity *self, size_t index);

void cleanup_data(YrEntity *self);

static const int PECORA_ANIM_FRAMES[] = {tx_pec_0, tx_pec_1};
static const YrAnimation PECORA_ANIM = {
    .frames = PECORA_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int PECORA_ATTACK_ANIM_FRAMES[] = {tx_pec_atk, tx_pec_0};
static const YrAnimation PECORA_ATTACK_ANIM = {
    .frames = PECORA_ATTACK_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int PECORA_HIT_ANIM_FRAMES[] = {tx_pec_hit, tx_pec_0};
static const YrAnimation PECORA_HIT_ANIM = {
    .frames = PECORA_HIT_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int BABBO_ANIM_FRAMES[] = {tx_bab_0, tx_bab_1};
static const YrAnimation BABBO_ANIM = {
    .frames = BABBO_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int BABBO_ATTACK_ANIM_FRAMES[] = {tx_bab_atk, tx_bab_0};
static const YrAnimation BABBO_ATTACK_ANIM = {
    .frames = BABBO_ATTACK_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int BABBO_HIT_ANIM_FRAMES[] = {tx_bab_hit, tx_bab_0};
static const YrAnimation BABBO_HIT_ANIM = {
    .frames = BABBO_HIT_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int PARROCO_ANIM_FRAMES[] = {tx_par_0, tx_par_1};
static const YrAnimation PARROCO_ANIM = {
    .frames = PARROCO_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int PARROCO_ATTACK_ANIM_FRAMES[] = {tx_par_atk, tx_par_0};
static const YrAnimation PARROCO_ATTACK_ANIM = {
    .frames = PARROCO_ATTACK_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int PARROCO_HIT_ANIM_FRAMES[] = {tx_par_hit, tx_par_0};
static const YrAnimation PARROCO_HIT_ANIM = {
    .frames = PARROCO_HIT_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int ANUBI_ANIM_FRAMES[] = {tx_anu_0, tx_anu_1};
static const YrAnimation ANUBI_ANIM = {
    .frames = ANUBI_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int ANUBI_ATTACK_ANIM_FRAMES[] = {tx_anu_atk, tx_anu_0};
static const YrAnimation ANUBI_ATTACK_ANIM = {
    .frames = ANUBI_ATTACK_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int ANUBI_HIT_ANIM_FRAMES[] = {tx_anu_hit, tx_anu_0};
static const YrAnimation ANUBI_HIT_ANIM = {
    .frames = ANUBI_HIT_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.250000f,
};

static const int ALBERO_ANIM_FRAMES[] = {tx_alb_0, tx_alb_1, tx_alb_2};
static const YrAnimation ALBERO_ANIM = {
    .frames = ALBERO_ANIM_FRAMES,
    .frame_count = 3,
    .duration = 0.400000f,
};

static const int FUOCO_ANIM_FRAMES[] = {tx_fuo_0, tx_fuo_1, tx_fuo_2};
static const YrAnimation FUOCO_ANIM = {
    .frames = FUOCO_ANIM_FRAMES,
    .frame_count = 3,
    .duration = 0.150000f,
};

static const int ESPLOSIONE_ANIM_FRAMES[] = {tx_exp_0, tx_exp_1};
static const YrAnimation ESPLOSIONE_ANIM = {
    .frames = ESPLOSIONE_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int DAMIGIANA_ROTTA_ANIM_FRAMES[] = {tx_dam_rot_0, tx_dam_rot_1};
static const YrAnimation DAMIGIANA_ROTTA_ANIM = {
    .frames = DAMIGIANA_ROTTA_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int ALBERO_ROTTO_ANIM_FRAMES[] = {tx_alb_rot_0, tx_alb_rot_1};
static const YrAnimation ALBERO_ROTTO_ANIM = {
    .frames = ALBERO_ROTTO_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int MANGIATOIA_ROTTA_ANIM_FRAMES[] = {tx_man_rot_0, tx_man_rot_1};
static const YrAnimation MANGIATOIA_ROTTA_ANIM = {
    .frames = MANGIATOIA_ROTTA_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int SUGHERA_ROTTA_ANIM_FRAMES[] = {tx_sug_rot_0, tx_sug_rot_1};
static const YrAnimation SUGHERA_ROTTA_ANIM = {
    .frames = SUGHERA_ROTTA_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int FICO_ROTTO_ANIM_FRAMES[] = {tx_fic_rot_0, tx_fic_rot_1};
static const YrAnimation FICO_ROTTO_ANIM = {
    .frames = FICO_ROTTO_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int PECORA_MORTA_ROTTA_ANIM_FRAMES[] = {tx_pem_rot_0, tx_pem_rot_1};
static const YrAnimation PECORA_MORTA_ROTTA_ANIM = {
    .frames = PECORA_MORTA_ROTTA_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int STATUINA_ROTTA_ANIM_FRAMES[] = {tx_sta_rot_0, tx_sta_rot_1};
static const YrAnimation STATUINA_ROTTA_ANIM = {
    .frames = STATUINA_ROTTA_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int FUOCO_SPENTO_ANIM_FRAMES[] = {tx_fuo_rot_0, tx_fuo_rot_1};
static const YrAnimation FUOCO_SPENTO_ANIM = {
    .frames = FUOCO_SPENTO_ANIM_FRAMES,
    .frame_count = 2,
    .duration = 0.200000f,
};

static const int ANUBI_MORTE_ANIM_FRAMES[] = {tx_anu_die_0, tx_anu_die_1, tx_anu_die_2, tx_anu_die_3, tx_anu_die_4, tx_anu_die_5, tx_anu_die_6};
static const YrAnimation ANUBI_MORTE_ANIM = {
    .frames = ANUBI_MORTE_ANIM_FRAMES,
    .frame_count = 7,
    .duration = 0.300000f,
};

static const int PORTALE_ANIM_FRAMES[] = {tx_por_0, tx_por_1, tx_por_2};
static const YrAnimation PORTALE_ANIM = {
    .frames = PORTALE_ANIM_FRAMES,
    .frame_count = 3,
    .duration = 0.150000f,
};

static const int PARROCO_MORTE_ANIM_FRAMES[] = {tx_par_die_0, tx_par_die_1, tx_par_die_2, tx_par_die_3, tx_par_die_4, tx_par_die_5};
static const YrAnimation PARROCO_MORTE_ANIM = {
    .frames = PARROCO_MORTE_ANIM_FRAMES,
    .frame_count = 6,
    .duration = 0.300000f,
};

#endif // YR_LEVEL_GEN_H
