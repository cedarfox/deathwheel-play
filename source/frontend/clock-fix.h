/* Foxware browser compatibility correction. SPDX-License-Identifier: GPL-3.0-only */
#ifndef FOXWARE_CLOCK_FIX_H
#define FOXWARE_CLOCK_FIX_H
#include <stdint.h>
/* -1: unchanged engine path; 0: matched original rule was handled. */
int dw_clock_override(const uint8_t *code);
#endif
