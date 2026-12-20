/* Browser frontend for Bunyon 0.5, Foxware preservation, December 2026.
 * SPDX-License-Identifier: GPL-3.0-only. Not an official Bunyon release.
 * All original adventure data and upstream engine logic remain unchanged. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <garglk/glk.h>
#include "main.h"
#include "game.h"
void glk_main(void);

__attribute__((import_module("env"),import_name("dw_input")))
extern int browser_input(int kind,char *buffer,int max);
__attribute__((import_module("env"),import_name("dw_put")))
extern void browser_put(int window,const char *text,int length);
__attribute__((import_module("env"),import_name("dw_clear")))
extern void browser_clear(int window);

struct fw_window {int id;};
struct fw_fileref {char *name;};
struct fw_stream {FILE *file;};
static struct fw_window windows[2];
static int window_count,input_mode;
static winid_t current,requested;
static char *line_buffer;
static glui32 line_max;
static unsigned char async_stack[262144];
static uint32_t async_data[2];
uint32_t dw_async_data(void){async_data[0]=(uint32_t)(uintptr_t)async_stack;async_data[1]=async_data[0]+sizeof(async_stack);return (uint32_t)(uintptr_t)async_data;}
int dw_save_size(void){return sizeof(struct GAME);}
winid_t glk_window_open(winid_t split,glui32 method,glui32 size,glui32 type,glui32 rock){
    (void)split;(void)method;(void)size;(void)type;(void)rock;
    if(window_count>=2)return NULL;windows[window_count].id=window_count;return &windows[window_count++];
}
void glk_set_window(winid_t w){current=w;}
void glk_window_clear(winid_t w){if(w)browser_clear(w->id);}
void glk_put_char(unsigned char ch){if(current){char c=ch;browser_put(current->id,&c,1);}}
void glk_put_string(char *text){if(current)browser_put(current->id,text,strlen(text));}
void glk_set_style(glui32 style){(void)style;}
void glk_stylehint_set(glui32 a,glui32 b,glui32 c,glsi32 d){(void)a;(void)b;(void)c;(void)d;}
void glk_window_set_echo_stream(winid_t w,strid_t s){(void)w;(void)s;}
glui32 glk_gestalt(glui32 selector,glui32 value){(void)value;return selector==gestalt_Version?0x705:0;}
void glk_request_char_event(winid_t w){requested=w;input_mode=1;}
void glk_cancel_char_event(winid_t w){if(w==requested&&input_mode==1)input_mode=0;}
void glk_request_line_event(winid_t w,char *buf,glui32 max,glui32 initial){(void)initial;requested=w;line_buffer=buf;line_max=max;input_mode=2;}
void glk_cancel_line_event(winid_t w,event_t *e){if(e)memset(e,0,sizeof(*e));if(w==requested&&input_mode==2)input_mode=0;}
void glk_select(event_t *event){
    int result=browser_input(input_mode,line_buffer,input_mode==2?line_max:0);
    memset(event,0,sizeof(*event));event->type=input_mode==1?evtype_CharInput:evtype_LineInput;
    event->win=requested;event->val1=result;
}
void glk_exit(void){exit(0);}
frefid_t glk_fileref_create_by_name(glui32 usage,char *name,glui32 rock){
    (void)usage;(void)rock;frefid_t f=calloc(1,sizeof(*f));if(f)f->name=strdup(name);return f;
}
strid_t glk_stream_open_file(frefid_t f,glui32 mode,glui32 rock){
    (void)rock;if(!f)return NULL;FILE *file=fopen(f->name,mode==filemode_Read?"r":"w");if(!file)return NULL;
    strid_t s=calloc(1,sizeof(*s));if(!s){fclose(file);return NULL;}s->file=file;return s;
}
glui32 glk_get_line_stream(strid_t s,char *buf,glui32 max){if(!s||!max||!fgets(buf,max,s->file)){if(max)buf[0]=0;return 0;}return strlen(buf);}
void glk_stream_close(strid_t s,stream_result_t *r){if(r)memset(r,0,sizeof(*r));if(s){fclose(s->file);free(s);}}
int main(int argc,char **argv){game_file=strdup("DEATHWHEEL");action=2;
    if(argc>1&&!strcmp(argv[1],"--decompile")){action=3;source_file=strdup("source.apl");}
    glk_main();return 0;}
