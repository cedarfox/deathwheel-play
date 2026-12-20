/* Minimal Glk-compatible declarations used by Bunyon, not a general Glk SDK.
 * Windows preservation adaptation, 2026. SPDX-License-Identifier: GPL-3.0-only */
#ifndef FOXWARE_BUNYON_GLK_H
#define FOXWARE_BUNYON_GLK_H
#include <stdint.h>
typedef uint32_t glui32;
typedef int32_t glsi32;
typedef struct fw_window *winid_t;
typedef struct fw_stream *strid_t;
typedef struct fw_fileref *frefid_t;
typedef struct { glui32 type; winid_t win; glui32 val1, val2; } event_t;
typedef struct { glui32 readcount, writecount; } stream_result_t;
enum { evtype_None=0, evtype_CharInput=2, evtype_LineInput=3 };
enum { wintype_TextBuffer=3, winmethod_Above=2, winmethod_Proportional=0x20 };
enum { style_Normal=0, style_Input=8 };
enum { stylehint_Weight=4, stylehint_Proportional=5, stylehint_TextColor=7,
       stylehint_BackColor=8, stylehint_ReverseColor=9 };
enum { fileusage_Transcript=2, fileusage_InputRecord=3, fileusage_TextMode=0x100 };
enum { filemode_Write=1, filemode_Read=2, gestalt_Version=0 };
#define keycode_Return ((glui32)0xfffffffa)
#define keycode_Escape ((glui32)0xfffffff8)
winid_t glk_window_open(winid_t,glui32,glui32,glui32,glui32);
void glk_set_window(winid_t);
void glk_window_clear(winid_t);
void glk_window_set_echo_stream(winid_t,strid_t);
void glk_put_char(unsigned char);
void glk_put_string(char *);
void glk_set_style(glui32);
void glk_stylehint_set(glui32,glui32,glui32,glsi32);
void glk_request_char_event(winid_t);
void glk_cancel_char_event(winid_t);
void glk_request_line_event(winid_t,char *,glui32,glui32);
void glk_cancel_line_event(winid_t,event_t *);
void glk_select(event_t *);
void glk_exit(void);
glui32 glk_gestalt(glui32,glui32);
frefid_t glk_fileref_create_by_name(glui32,char *,glui32);
strid_t glk_stream_open_file(frefid_t,glui32,glui32);
glui32 glk_get_line_stream(strid_t,char *,glui32);
void glk_stream_close(strid_t,stream_result_t *);
#endif
