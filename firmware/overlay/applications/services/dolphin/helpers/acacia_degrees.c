#include "acacia_degrees.h"

#include <stdio.h>
#include <string.h>

#define BLUE_LODGE_COUNT 3
#define BLUE_LODGE_LAST  3
#define YORK_FIRST       4
#define YORK_LAST        13
#define SCOTTISH_FIRST   4
#define SCOTTISH_LAST    32
#define SCOTTISH_SUPER   33

#define NO_PATH_NAME "Master Mason (choose a path)"
#define SUPER_NAME   "Super Secret, Invite Only"

static const char blue_lodge[] = "Entered Apprentice\0"
                                 "Fellowcraft\0"
                                 "Master Mason\0";

static const char york_names[] = "Mark Master\0"
                                 "Past Master\0"
                                 "Most Excellent Master\0"
                                 "Royal Arch Mason\0"
                                 "Royal Master\0"
                                 "Select Master\0"
                                 "Super Excellent Master\0"
                                 "Order of the Red Cross\0"
                                 "Order of Malta\0"
                                 "Order of the Temple\0";

static const char scottish_names[] = "Secret Master\0"
                                     "Perfect Master\0"
                                     "Intimate Secretary\0"
                                     "Provost and Judge\0"
                                     "Intendant of the Building\0"
                                     "Elu of the Nine\0"
                                     "Elu of the Fifteen\0"
                                     "Elu of the Twelve\0"
                                     "Master Architect\0"
                                     "Royal Arch of Solomon\0"
                                     "Perfect Elu\0"
                                     "Knight of the East\0"
                                     "Prince of Jerusalem\0"
                                     "Knight of the East and West\0"
                                     "Knight Rose Croix\0"
                                     "Pontiff\0"
                                     "Master of the Symbolic Lodge\0"
                                     "Noachite or Prussian Knight\0"
                                     "Knight of the Royal Axe\0"
                                     "Chief of the Tabernacle\0"
                                     "Prince of the Tabernacle\0"
                                     "Knight of the Brazen Serpent\0"
                                     "Prince of Mercy\0"
                                     "Knight Commander of the Temple\0"
                                     "Knight of the Sun\0"
                                     "Scottish Knight of St. Andrew\0"
                                     "Knight Kadosh\0"
                                     "Inspector Inquisitor\0"
                                     "Master of the Royal Secret\0";

static const char joke_names[] = "Keeper of the Canned Green Beans\0"
                                 "Knight of the Pancake Breakfast\0"
                                 "Rider of the Goat\0"
                                 "Reader of the Previous Minutes\0"
                                 "Grand Balloter of the Light Bulb\0"
                                 "Past Master of \"Not How We Did It\"\0"
                                 "Still Waiting on the Illuminati Check\0"
                                 "Keeper of \"It's a Secret\"\0"
                                 "Grand Pancake Flipper\0"
                                 "Grand Inquisitor of Points In or Out\0"
                                 "Prince of the Spaghetti Dinner\0"
                                 "Knight of the Secret Handshake\0"
                                 "Chairman of World Domination (Tabled)\0"
                                 "Grand Washer of Breakfast Dishes\0"
                                 "Sublime Reheater of the Sausage\0"
                                 "Keeper of the Coffee Pot\0"
                                 "Bought the Ring on Amazon\0"
                                 "Exalted Asker of 2B1ASK1\0"
                                 "Grand Lizard Person, Retired\0"
                                 "Volunteered for Senior Deacon Again\0"
                                 "Knight of the Folding Chair\0"
                                 "Most Excellent Debater of Dues\0"
                                 "Guardian of the Thermostat\0"
                                 "Knight of the Square and Compass Bumper Sticker\0"
                                 "Knight of the Tiny Parade Car\0"
                                 "Prince of the Unfinished Proficiency\0"
                                 "Grand Treasurer of the Festive Board\0"
                                 "Certified National Treasure Expert\0"
                                 "Thrice Illustrious Latecomer\0"
                                 "Supreme Grand Green Bean\0"
                                 "Grand Steward of the Ice Machine\0"
                                 "Knight of the Name Tag\0"
                                 "Keeper of the Sacred Tupperware\0"
                                 "Prince of the Parking Lot\0"
                                 "Knight of the Long Toast\0"
                                 "Grand Master of the Group Photo\0"
                                 "Illustrious Finder of Reading Glasses\0"
                                 "Most Venerable Early Bird\0"
                                 "Grand Marshal of the Buffet Line\0"
                                 "Knight of the Last Donut\0"
                                 "Grand Herald of Announcements\0"
                                 "Knight of the Raffle Ticket\0"
                                 "Grand Custodian of the Coffee Filters\0"
                                 "Exalted Keeper of the Spare Batteries\0"
                                 "Most Patient Listener to Past Masters\0"
                                 "Grand Archivist of Old Photos\0"
                                 "Grand Commander of Casseroles\0"
                                 "Knight of the Second Helping\0"
                                 "Prince of the Perfect Parallel Park\0"
                                 "Ultimate Grand Green Bean Emeritus\0";

// Each name table is one blob of NUL-terminated strings, not an array of pointers:
// it saves the pointer tables' flash, which the firmware image is short of.
static const char* acacia_nth(const char* blob, unsigned n) {
    while(n--)
        blob += strlen(blob) + 1;
    return blob;
}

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

    if(level <= BLUE_LODGE_LAST) return acacia_nth(blue_lodge, level - 1);

    switch(path) {
    case AcaciaPathYork:
        if(level <= YORK_LAST) return acacia_nth(york_names, level - YORK_FIRST);
        return acacia_nth(joke_names, level - (YORK_LAST + 1));
    case AcaciaPathScottish:
        if(level <= SCOTTISH_LAST) return acacia_nth(scottish_names, level - SCOTTISH_FIRST);
        if(level == SCOTTISH_SUPER) return SUPER_NAME;
        return acacia_nth(joke_names, level - (SCOTTISH_SUPER + 1));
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

void acacia_wrap_words(char* text, AcaciaWidthFn width, void* context, size_t max_width) {
    char* line = text;
    char* last_space = NULL;

    for(char* p = text;; p++) {
        if(*p != ' ' && *p != '\0') continue;

        char end = *p;
        *p = '\0';
        bool fits = width(context, line) <= max_width;
        *p = end;

        if(!fits && last_space) {
            // Break at the previous space and measure the new line from its start
            *last_space = '\n';
            line = last_space + 1;
            last_space = NULL;
            p = line - 1;
            continue;
        }
        if(end == '\0') break;
        last_space = p;
    }
}
