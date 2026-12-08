#include "acacia_degrees.h"

#include <stdio.h>

#define BLUE_LODGE_COUNT 3
#define BLUE_LODGE_LAST  3
#define YORK_FIRST       4
#define YORK_LAST        13
#define SCOTTISH_FIRST   4
#define SCOTTISH_LAST    32
#define SCOTTISH_SUPER   33

#define NO_PATH_NAME "Master Mason (choose a path)"
#define SUPER_NAME   "Super Secret, Invite Only"

static const char* const blue_lodge[] = {
    "Entered Apprentice",
    "Fellowcraft",
    "Master Mason",
};

static const char* const york_names[] = {
    "Mark Master",
    "Past Master",
    "Most Excellent Master",
    "Royal Arch Mason",
    "Royal Master",
    "Select Master",
    "Super Excellent Master",
    "Order of the Red Cross",
    "Order of Malta",
    "Order of the Temple",
};

static const char* const scottish_names[] = {
    "Secret Master",
    "Perfect Master",
    "Intimate Secretary",
    "Provost and Judge",
    "Intendant of the Building",
    "Elu of the Nine",
    "Elu of the Fifteen",
    "Elu of the Twelve",
    "Master Architect",
    "Royal Arch of Solomon",
    "Perfect Elu",
    "Knight of the East",
    "Prince of Jerusalem",
    "Knight of the East and West",
    "Knight Rose Croix",
    "Pontiff",
    "Master of the Symbolic Lodge",
    "Noachite or Prussian Knight",
    "Knight of the Royal Axe",
    "Chief of the Tabernacle",
    "Prince of the Tabernacle",
    "Knight of the Brazen Serpent",
    "Prince of Mercy",
    "Knight Commander of the Temple",
    "Knight of the Sun",
    "Scottish Knight of St. Andrew",
    "Knight Kadosh",
    "Inspector Inquisitor",
    "Master of the Royal Secret",
};

static const char* const joke_names[] = {
    "Keeper of the Canned Green Beans",
    "Knight of the Pancake Breakfast",
    "Rider of the Goat",
    "Reader of the Previous Minutes",
    "Grand Balloter of the Light Bulb",
    "Past Master of \"Not How We Did It\"",
    "Still Waiting on the Illuminati Check",
    "Keeper of \"It's a Secret\"",
    "Grand Pancake Flipper",
    "Grand Inquisitor of Points In or Out",
    "Prince of the Spaghetti Dinner",
    "Knight of the Secret Handshake",
    "Chairman of World Domination (Tabled)",
    "Grand Washer of Breakfast Dishes",
    "Sublime Reheater of the Sausage",
    "Keeper of the Coffee Pot",
    "Bought the Ring on Amazon",
    "Exalted Asker of 2B1ASK1",
    "Grand Lizard Person, Retired",
    "Volunteered for Senior Deacon Again",
    "Knight of the Folding Chair",
    "Most Excellent Debater of Dues",
    "Guardian of the Thermostat",
    "Knight of the Square and Compass Bumper Sticker",
    "Knight of the Tiny Parade Car",
    "Prince of the Unfinished Proficiency",
    "Grand Treasurer of the Festive Board",
    "Certified National Treasure Expert",
    "Thrice Illustrious Latecomer",
    "Supreme Grand Green Bean",
    "Grand Steward of the Ice Machine",
    "Knight of the Name Tag",
    "Keeper of the Sacred Tupperware",
    "Prince of the Parking Lot",
    "Knight of the Long Toast",
    "Grand Master of the Group Photo",
    "Illustrious Finder of Reading Glasses",
    "Most Venerable Early Bird",
    "Grand Marshal of the Buffet Line",
    "Knight of the Last Donut",
    "Grand Herald of Announcements",
    "Knight of the Raffle Ticket",
    "Grand Custodian of the Coffee Filters",
    "Exalted Keeper of the Spare Batteries",
    "Most Patient Listener to Past Masters",
    "Grand Archivist of Old Photos",
    "Grand Commander of Casseroles",
    "Knight of the Second Helping",
    "Prince of the Perfect Parallel Park",
    "Ultimate Grand Green Bean Emeritus",
};

// Level 0 counts as 1, levels above ACACIA_LEVEL_MAX count as the max.
static uint8_t acacia_clamp_level(uint8_t level) {
    if(level < 1) return 1;
    if(level > ACACIA_LEVEL_MAX) return ACACIA_LEVEL_MAX;
    return level;
}

// A path outside the enum counts as "no path chosen".
static AcaciaPath acacia_clamp_path(AcaciaPath path) {
    if((unsigned)path >= (unsigned)AcaciaPathCount) return AcaciaPathNone;
    return path;
}

const char* acacia_degree_name(uint8_t level, AcaciaPath path) {
    level = acacia_clamp_level(level);
    path = acacia_clamp_path(path);

    if(level <= BLUE_LODGE_LAST) return blue_lodge[level - 1];

    switch(path) {
    case AcaciaPathYork:
        if(level <= YORK_LAST) return york_names[level - YORK_FIRST];
        return joke_names[level - (YORK_LAST + 1)];
    case AcaciaPathScottish:
        if(level <= SCOTTISH_LAST) return scottish_names[level - SCOTTISH_FIRST];
        if(level == SCOTTISH_SUPER) return SUPER_NAME;
        return joke_names[level - (SCOTTISH_SUPER + 1)];
    default:
        return NO_PATH_NAME;
    }
}

bool acacia_degree_label(uint8_t level, AcaciaPath path, char* out, size_t out_size) {
    level = acacia_clamp_level(level);
    path = acacia_clamp_path(path);

    bool mark = true;
    unsigned number = level;
    bool york_prefix = false;

    if(level <= BLUE_LODGE_LAST) {
        // Blue Lodge: plain number with a mark.
    } else if(path == AcaciaPathNone) {
        number = BLUE_LODGE_LAST;
    } else if(path == AcaciaPathYork && level <= YORK_LAST) {
        york_prefix = true;
        mark = false;
    }

    if(out != NULL && out_size > 0) {
        if(york_prefix) {
            snprintf(out, out_size, "York %u", number);
        } else {
            snprintf(out, out_size, "%u", number);
        }
    }
    return mark;
}
