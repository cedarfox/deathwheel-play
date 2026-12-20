/* Death Wheel clock correction, Foxware 2026. SPDX-License-Identifier: GPL-3.0-only.
 * Matches only the three complete original rule bodies below. Original game
 * bytes and save layout stay unchanged; shared timers and RNG draws stay intact.
 */
#include <stdint.h>
#include <string.h>
#include "garglk/glk.h"
#include "game.h"
#include "main.h"
#include "clock-fix.h"
extern void opcode_E6(int room,int item);
static const uint8_t sunset[] = {0xc2, 0x0e, 0xfa, 0x05, 0xda, 0x0f, 0xc5, 0x12, 0xda, 0x08, 0xc5, 0x06, 0xe1, 0x0e, 0xfa, 0x05, 0xff, 0xfa, 0x05, 0xff, 0xda, 0x10, 0xc0, 0x26, 0xc0, 0x25, 0xc0, 0x1f, 0xc0, 0x29, 0xc0, 0x1c, 0xc0, 0x1b, 0x2c, 0xe1, 0x0e, 0xff};
static const uint8_t sunrise[] = {0xc1, 0x0e, 0xfa, 0x05, 0xda, 0x06, 0xc6, 0x13, 0xfa, 0x05, 0xff, 0xda, 0x0e, 0xc6, 0x05, 0xe2, 0x0e, 0xda, 0x08, 0xc0, 0x26, 0xc0, 0x25, 0xc0, 0x1f, 0x2d, 0xfa, 0x05, 0xff};
static const uint8_t sleep[] = {0xda, 0x13, 0xbf, 0x26, 0x3c, 0xde, 0x2c, 0xfa, 0x05, 0xf6, 0x08, 0xda, 0x05, 0xc6, 0x18, 0xf7, 0x18, 0xfa, 0x05, 0xff, 0x3d, 0xff};
static int matches(const uint8_t *code,const uint8_t *rule,size_t length){
    uintptr_t start=(uintptr_t)game,p=(uintptr_t)code;
    return p>=start && p-start<=(uintptr_t)game_size &&
        length<=(uintptr_t)game_size-(p-start) && memcmp(code,rule,length)==0;
}
static int normalized_hour(int hour){return ((hour%24)+24)%24;}
static void message(int number){print_the_string(number);gprintf(" ");}
int dw_clock_override(const uint8_t *code){
    if(matches(code,sunset,sizeof(sunset))){
        int hour=normalized_hour(gm->timers[5]);
        int before=get_bit(gm->bitflags,14),night=hour>=19 || hour<6;
        gm->timers[5]=hour;
        set_bit(gm->bitflags,14,night);
        /* Room exclusions suppress announcements, never the night state. */
        if(!before && night && gm->locn!=38 && gm->locn!=37 && gm->locn!=31 &&
           gm->locn!=41 && gm->locn!=28 && gm->locn!=27)message(44);
        if(before && !night && gm->locn!=38 && gm->locn!=37 && gm->locn!=31)message(45);
        return 0;
    }
    /* The 100% sunset rule above now handles both transitions. Keeping the
       original implicit-rule loop also preserves the sunrise RNG draw. */
    if(matches(code,sunrise,sizeof(sunrise)))return 0;
    if(matches(code,sleep,sizeof(sleep))){
        if(gm->locn==38){
            message(60);
            opcode_E6(0,44); /* Preserve the original wet-clothes effect. */
            gm->timers[5]=normalized_hour(gm->timers[5]+8);
        }else message(61);
        return 0;
    }
    return -1;
}
