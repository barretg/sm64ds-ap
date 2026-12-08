#include "modapi.h"
static const SM64DSModApi *A; static int n;
static void frame(void *) { if (n++ % 300 == 0) A->log(A, "frame %d sublevel %d", n, *(signed char *)A->symbol(A, "_gCurrentSublevel")); }
static int spawn(unsigned id, unsigned p, const float *pos, void *) { if (id == 0x10d || id == 0xb3) A->log(A, "spawn %x %x", id, p); return 1; }
extern "C" __declspec(dllexport) int sm64ds_mod_main(const SM64DSModApi *a) {
    A = a; a->log(a, "AP poc on game %s api %u", a->game_version, a->version);
    a->on_frame(a, frame, 0); a->on_actor_spawn(a, spawn, 0); return 0; }
