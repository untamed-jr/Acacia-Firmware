#include <stdio.h>
#include <string.h>

#include "acacia_degrees.h"
#include "acacia_levels.h"

static int failures = 0;

#define CHECK(cond)                                                         \
    do {                                                                    \
        if(!(cond)) {                                                       \
            printf("%s:%d: CHECK failed: %s\n", __FILE__, __LINE__, #cond); \
            failures++;                                                     \
        }                                                                   \
    } while(0)

#define STR(actual, expected)                           \
    do {                                                \
        const char* a_ = (actual);                      \
        if(a_ == NULL || strcmp(a_, (expected)) != 0) { \
            printf(                                     \
                "%s:%d: got \"%s\", want \"%s\"\n",     \
                __FILE__,                               \
                __LINE__,                               \
                a_ ? a_ : "(null)",                     \
                (expected));                            \
            failures++;                                 \
        }                                               \
    } while(0)

#define LABEL(level, path, text, mark)                                      \
    do {                                                                    \
        char buf_[32];                                                      \
        bool m_ = acacia_degree_label((level), (path), buf_, sizeof(buf_)); \
        if(strcmp(buf_, (text)) != 0 || m_ != (mark)) {                     \
            printf(                                                         \
                "%s:%d: label(%d,%d) got \"%s\"/%d, want \"%s\"/%d\n",      \
                __FILE__,                                                   \
                __LINE__,                                                   \
                (int)(level),                                               \
                (int)(path),                                                \
                buf_,                                                       \
                (int)m_,                                                    \
                (text),                                                     \
                (int)(mark));                                               \
            failures++;                                                     \
        }                                                                   \
    } while(0)

static const unsigned long momentum[] = {100,  200,  300,  450,  600,  750,  950,  1150,
                                         1350, 1600, 1850, 2100, 2400, 2700, 3000, 3350,
                                         3700, 4050, 4450, 4850, 5250, 5700, 6150, 6600,
                                         7100, 7600, 8100, 8650, 9999};

// Fake font for the wrap tests: every character is 6 pixels wide.
static size_t width6(void* ctx, const char* text) {
    (void)ctx;
    return strlen(text) * 6;
}

#define WRAP(input, max_width, expected)                    \
    do {                                                    \
        char buf_[64];                                      \
        strcpy(buf_, (input));                              \
        acacia_wrap_words(buf_, width6, NULL, (max_width)); \
        STR(buf_, (expected));                              \
    } while(0)

int main(void) {
    CHECK(AcaciaPathCount == 3);
    STR(acacia_degree_name(1, AcaciaPathNone), "Entered Apprentice");
    STR(acacia_degree_name(2, AcaciaPathYork), "Fellowcraft");
    STR(acacia_degree_name(3, AcaciaPathScottish), "Master Mason");
    STR(acacia_degree_name(4, AcaciaPathNone), "Master Mason (choose a path)");
    STR(acacia_degree_name(4, AcaciaPathYork), "Mark Master");
    STR(acacia_degree_name(13, AcaciaPathYork), "Order of the Temple");
    STR(acacia_degree_name(14, AcaciaPathYork), "Keeper of the Canned Green Beans");
    STR(acacia_degree_name(33, AcaciaPathYork), "Volunteered for Senior Deacon Again");
    STR(acacia_degree_name(63, AcaciaPathYork), "Ultimate Grand Green Bean Emeritus");
    STR(acacia_degree_name(4, AcaciaPathScottish), "Secret Master");
    STR(acacia_degree_name(32, AcaciaPathScottish), "Master of the Royal Secret");
    STR(acacia_degree_name(33, AcaciaPathScottish), "Super Secret, Invite Only");
    STR(acacia_degree_name(34, AcaciaPathScottish), "Keeper of the Canned Green Beans");
    STR(acacia_degree_name(63, AcaciaPathScottish), "Supreme Grand Green Bean");

    // clamps
    STR(acacia_degree_name(0, AcaciaPathYork), "Entered Apprentice");
    STR(acacia_degree_name(200, AcaciaPathYork), "Ultimate Grand Green Bean Emeritus");
    STR(acacia_degree_name(5, (AcaciaPath)7), "Master Mason (choose a path)");

    // labels
    LABEL(3, AcaciaPathNone, "3", true);
    LABEL(10, AcaciaPathNone, "3", true);
    LABEL(7, AcaciaPathYork, "York 7", false);
    LABEL(14, AcaciaPathYork, "14", true);
    LABEL(18, AcaciaPathScottish, "18", true);
    LABEL(63, AcaciaPathScottish, "63", true);
    LABEL(0, AcaciaPathYork, "1", true);
    LABEL(13, AcaciaPathYork, "York 13", false);
    LABEL(3, AcaciaPathYork, "3", true);
    LABEL(4, AcaciaPathScottish, "4", true);
    LABEL(255, AcaciaPathScottish, "63", true);

    // a small buffer truncates safely
    {
        char small[2] = {'x', 'x'};
        acacia_degree_label(14, AcaciaPathYork, small, sizeof(small));
        CHECK(strcmp(small, "1") == 0);
        char untouched[1] = {'x'};
        acacia_degree_label(14, AcaciaPathYork, untouched, 0);
        CHECK(untouched[0] == 'x');
        (void)acacia_degree_label(14, AcaciaPathYork, NULL, 8);
    }

    // every level on every path: sane name, no degree sign
    for(int p = 0; p < AcaciaPathCount; p++) {
        for(int level = 1; level <= ACACIA_LEVEL_MAX; level++) {
            const char* name = acacia_degree_name((uint8_t)level, (AcaciaPath)p);
            CHECK(name != NULL);
            if(name) {
                CHECK(strlen(name) > 0);
                CHECK(strlen(name) <= ACACIA_NAME_MAX_LEN);
                for(const char* c = name; *c; c++)
                    CHECK((unsigned char)*c < 0x80);
            }
        }
    }

    // word wrap: break at the last space that fits, never inside a word
    WRAP("", 60, "");
    WRAP("Short", 60, "Short");
    WRAP("Knight of the Square", 60, "Knight of\nthe Square");
    WRAP(
        "Knight of the Square and Compass Bumper Sticker",
        60,
        "Knight of\nthe Square\nand\nCompass\nBumper\nSticker");
    WRAP("Supercalifragilistic word", 60, "Supercalifragilistic\nword");
    WRAP(
        "Knight of the Square and Compass Bumper Sticker",
        120,
        "Knight of the Square\nand Compass Bumper\nSticker");

    // thresholds
    static const uint32_t levels[] = ACACIA_DOLPHIN_LEVELS;
    const size_t n = sizeof(levels) / sizeof(levels[0]);
    CHECK(n == 62);
    if(n == 62) {
        for(size_t i = 0; i < sizeof(momentum) / sizeof(momentum[0]); i++)
            CHECK(levels[i] == momentum[i]);
        for(size_t i = 29; i <= 61; i++)
            CHECK(levels[i] - levels[i - 1] == 1349 + 25 * (i - 28));
        CHECK(levels[61] == 68541);
    }

    if(failures) {
        printf("FAILED: %d check(s)\n", failures);
        return 1;
    }
    printf("OK: all checks passed\n");
    return 0;
}
