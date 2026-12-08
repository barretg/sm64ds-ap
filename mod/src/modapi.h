// SM64DS PC port code-mod ABI (api 3, size 0xa0), recovered from game 1.1.0.
#pragma once
#include <stdint.h>
struct SM64DSDraw {                    // size 0x40
    uint32_t size; int w, h; void *frame;
    void (*rect)(const SM64DSDraw *, int x, int y, int w, int h, uint32_t argb);
    void (*image)(const SM64DSDraw *, int image, int x, int y, int w, int h, uint32_t argb);
    void (*text)(const SM64DSDraw *, int x, int y, int scale, uint32_t argb, const char *);
    int (*text_width)(const SM64DSDraw *, int scale, const char *);
};
struct SM64DSInput;
struct SM64DSModApi {
    uint32_t size, version;            // 0x00
    const char *game_version;          // 0x08
    const void *reserved[3];           // 0x0c
    void (*log)(const SM64DSModApi *, const char *, ...);                                   // 0x18
    const char *(*setting)(const SM64DSModApi *, const char *);
    int (*on_frame)(const SM64DSModApi *, void (*)(void *), void *);                        // 0x20
    int (*on_level_load)(const SM64DSModApi *, void (*)(int, void *), void *);
    int (*on_file)(const SM64DSModApi *, const char *, unsigned (*)(const char *, unsigned char **, unsigned, void *), void *);
    void *(*(*replace_actor)(const SM64DSModApi *, unsigned, void *(*)()))();
    void *(*symbol)(const SM64DSModApi *, const char *);                                    // 0x30
    void *(*alloc)(const SM64DSModApi *, unsigned);
    void (*free)(const SM64DSModApi *, void *);
    int (*on_draw)(const SM64DSModApi *, void (*)(const SM64DSDraw *, void *), void *);     // 0x3c (api 2)
    int (*image_load)(const SM64DSModApi *, const char *);
    int (*input_read)(const SM64DSModApi *, SM64DSInput *);
    int (*key_down)(const SM64DSModApi *, int);
    void (*input_own)(const SM64DSModApi *, int);
    int (*camera_set)(const SM64DSModApi *, const float *, const float *, float);           // 0x50
    void (*camera_release)(const SM64DSModApi *);
    int (*screen_to_ray)(const SM64DSModApi *, float, float, float *, float *);
    int (*world_to_screen)(const SM64DSModApi *, const float *, float *, float *);
    void *(*actor_spawn)(const SM64DSModApi *, unsigned, unsigned, const float *, int);     // 0x60
    int (*on_actor_spawn)(const SM64DSModApi *, int (*)(unsigned, unsigned, const float *, void *), void *);
    int (*ground_height)(const SM64DSModApi *, float, float, float, float *);
    int (*ray_level)(const SM64DSModApi *, const float *, const float *, float *);
    void (*sfx_play)(const SM64DSModApi *, unsigned, unsigned, const float *);              // 0x70
    void (*effect_play)(const SM64DSModApi *, unsigned, const float *);
    int (*sound_load)(const SM64DSModApi *, const char *);
    void (*sound_play)(const SM64DSModApi *, int, float, float);
    int (*level_load)(const SM64DSModApi *, int, int, int);                                 // 0x80
    const char *(*data_folder)(const SM64DSModApi *);
};
static_assert(sizeof(void *) == 4, "32-bit only");
