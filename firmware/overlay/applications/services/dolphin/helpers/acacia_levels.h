#pragma once

// Dolphin level thresholds (XP needed to reach level n+1), 62 entries for
// levels up to ACACIA_LEVEL_MAX (63). The first 29 are Momentum's own list.
// From entry 29 on each step grows: entry[i] - entry[i-1] = 1349 + 25 * (i - 28).
// The last entry is 68541. Written out as literals, not computed at runtime.
#define ACACIA_DOLPHIN_LEVELS                                                                   \
    {100,   200,   300,   450,   600,   750,   950,   1150,  1350,  1600,  1850,  2100,  2400,  \
     2700,  3000,  3350,  3700,  4050,  4450,  4850,  5250,  5700,  6150,  6600,  7100,  7600,  \
     8100,  8650,  9999,  11373, 12772, 14196, 15645, 17119, 18618, 20142, 21691, 23265, 24864, \
     26488, 28137, 29811, 31510, 33234, 34983, 36757, 38556, 40380, 42229, 44103, 46002, 47926, \
     49875, 51849, 53848, 55872, 57921, 59995, 62094, 64218, 66367, 68541}
