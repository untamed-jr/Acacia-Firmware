#pragma once

// Acacia degree names and labels. Pure C, no Flipper headers, so it can be
// unit-tested on the host. Strings never contain a degree sign: the firmware
// fonts have no glyph for it, so acacia_degree_label only reports whether the
// caller should draw a mark after the text.

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    AcaciaPathNone = 0,
    AcaciaPathYork = 1,
    AcaciaPathScottish = 2,
    AcaciaPathCount,
} AcaciaPath;

#define ACACIA_LEVEL_MAX    63
#define ACACIA_NAME_MAX_LEN 48

// Level 0 counts as 1, a level above ACACIA_LEVEL_MAX counts as 63, and a path
// of AcaciaPathCount or more counts as AcaciaPathNone.

// Returns a static string, never NULL.
const char* acacia_degree_name(uint8_t level, AcaciaPath path);

// Writes the line-2 text with snprintf (truncating to out_size) and returns
// true when a degree mark should be drawn after it. With out == NULL or
// out_size == 0 nothing is written, and the mark flag is still returned.
bool acacia_degree_label(uint8_t level, AcaciaPath path, char* out, size_t out_size);

// Measures the drawn width of text, in pixels.
typedef size_t (*AcaciaWidthFn)(void* context, const char* text);

// Wraps text in place for drawing: replaces the last space that keeps a line within
// max_width with '\n', so lines break between words. A single word wider than
// max_width stays on its own line.
void acacia_wrap_words(char* text, AcaciaWidthFn width, void* context, size_t max_width);

#ifdef __cplusplus
}
#endif
