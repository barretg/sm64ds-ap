// Archipelago support for the SM64DS PC port.
//
// The AP client (Python) owns the multiworld connection. This DLL talks to it
// over loopback TCP with one text command per line:
//   client -> game:  V <name> <index> <value> | GO | M <text> | KILL | LIFE <n> | COIN <n>
//   game -> client:  HELLO <ver> | L <location> | DEATH | GOAL | AT <sublevel> <character>
// The client always sends complete state (never deltas), so reconnecting is safe.
//
// "Collected in the save" means "location checked"; what the player OWNS comes
// only from the client. The two are kept apart by the hooks below.
#define _CRT_SECURE_NO_WARNINGS
#include <winsock2.h>
#include <stdio.h>
#include <stdlib.h>
#include "modapi.h"
#include "hook.h"
#include "blocks.h"
#include "oneups.h"

typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef int8_t s8; typedef int16_t s16;
static const SM64DSModApi *A;
#define LOG(...) A->log(A, __VA_ARGS__)

// ---- location ids (offsets; the world adds its base id) ----
enum { LOC_STAR = 0, LOC_KEY = 300, LOC_SWITCH = 310, LOC_CANNON = 320, LOC_RABBIT = 400, LOC_SILVER = 500, LOC_BLOCK = 800, LOC_ONEUP = 850, LOC_MAX = 1000 };
enum { COURSES = 30, KEY_FIRST_CHAR = 2 };

// ---- game memory ----
#pragma pack(push, 1)
struct Save { u32 magic, flags1, flags2, rabbits, cannons; u8 stars[30], coins[15], character, ctrl; };
struct Gate { s8 stars, flag; s8 rest[0]; };
#pragma pack(pop)
static Save *save; static s8 *subl; static u8 *gameMode; static s8 *lives; static void **players; static s8 *stageStars; static u8 *starId;
static const s8 LEVEL_OF[52] = {-1,29,29,29,29,29,0,1,2,2,3,3,4,5,6,6,7,7,8,9,9,10,11,11,12,12,12,13,14,21,22,23,24,25,26,15,15,16,16,17,17,-1,28,27,18,18,19,19,20,20,29,29};
static int course() { int s = *subl; return s >= 0 && s < 52 ? LEVEL_OF[s] : -1; }
template <class T> static T &at(void *p, int off) { return *(T *)((u8 *)p + off); }

// ---- state from the client ----
struct State {
    int ready, stars, keys, chars = 8, sw, start = 3, minigames;
    int moverando, capsanity, silversanity, cannonsanity, minigamekeys, switchrando, swdone, keydone;
    int moves[4], caps[3], cannons, silver[COURSES], shuffle, entr[52], gate[4] = {12, 30, 50, 80}, checked[COURSES];
} st, in;
static struct { const char *name; int *base; int n; } VARS[] = {
#define V1(x) {#x, (int *)&in.x, 1}
#define VN(x) {#x, (int *)in.x, int(sizeof in.x / 4)}
    V1(stars), V1(keys), V1(chars), V1(sw), V1(start), V1(minigames), V1(moverando), V1(capsanity), V1(silversanity),
    V1(cannonsanity), V1(minigamekeys), V1(switchrando), V1(swdone), V1(keydone), V1(cannons), V1(shuffle), VN(entr), VN(moves), VN(caps), VN(silver), VN(gate), VN(checked)};

// ---- connection ----
static SOCKET sock = INVALID_SOCKET; static bool up; static int retry, port; static char rx[16384]; static int rxn;
static u8 sent[LOC_MAX];
static char toast[4][120]; static int toastT[4];
static void say(const char *s) {
    for (int i = 0; i < 3; ++i) { memcpy(toast[i], toast[i + 1], 120); toastT[i] = toastT[i + 1]; }
    strncpy(toast[3], s, 119); toastT[3] = 180; LOG("%s", s);
}
static void tx(const char *f, ...) {
    char b[256]; va_list a; va_start(a, f); int n = vsnprintf(b, 250, f, a); va_end(a); b[n++] = '\n';
    if (up) send(sock, b, n, 0);
}
static void check(int loc) { if (loc >= 0 && loc < LOC_MAX && !sent[loc]) { sent[loc] = 1; tx("L %d", loc); LOG("check %d", loc); } }
static bool active() { return st.ready && *gameMode == 0; }
static void **scene; static bool inStage() { return *scene && at<u16>(*scene, 0xc) == 3; }   // the title and the menus keep the last sublevel and player

static int wantKill, wantLives; static void (*killPlayer)(); static bool linkKill, won;
static void died() { if (!linkKill) tx("DEATH"); linkKill = false; }
static void line(char *s) {
    char n[32]; int i, v;
    if (sscanf(s, "V %31s %d %d", n, &i, &v) == 3) {
        for (auto &x : VARS) if (!strcmp(x.name, n) && i >= 0 && i < x.n) x.base[i] = v;
    } else if (!strcmp(s, "GO")) { in.ready = 1; st = in; }
    else if (s[0] == 'M' && s[1] == ' ') say(s + 2);
    else if (!strcmp(s, "KILL")) wantKill = 600;
    else if (sscanf(s, "LIFE %d", &v) == 1) wantLives += v;
}
static void net() {
    if (!port) return;
    if (sock == INVALID_SOCKET) {
        if (retry-- > 0) return;
        retry = 60; sock = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP); if (sock == INVALID_SOCKET) return;
        u_long nb = 1; ioctlsocket(sock, FIONBIO, &nb);
        sockaddr_in a = {}; a.sin_family = AF_INET; a.sin_port = htons(u16(port)); a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        connect(sock, (sockaddr *)&a, sizeof a); return;
    }
    if (!up) {
        fd_set w, e; FD_ZERO(&w); FD_ZERO(&e); FD_SET(sock, &w); FD_SET(sock, &e); timeval t = {0, 0};
        select(0, 0, &w, &e, &t);
        if (FD_ISSET(sock, &w)) {      // say everything again: the last client may not have heard it
            up = true; rxn = 0; tx("HELLO 1"); LOG("client connected");
            for (int i = 0; i < LOC_MAX; ++i) if (sent[i]) tx("L %d", i);
            if (won) tx("GOAL");
        }
        else if (FD_ISSET(sock, &e) || ++retry > 300) { closesocket(sock); sock = INVALID_SOCKET; retry = 60; }
        return;
    }
    for (;;) {
        int n = recv(sock, rx + rxn, int(sizeof rx - 1 - rxn), 0);
        if (n > 0) {
            rxn += n; rx[rxn] = 0; char *p = rx, *e;
            while ((e = strchr(p, '\n'))) { *e = 0; if (e > p && e[-1] == '\r') e[-1] = 0; line(p); p = e + 1; }
            rxn -= int(p - rx); memmove(rx, p, rxn);
            if (rxn >= int(sizeof rx) - 1) rxn = 0;
        } else if (n < 0 && WSAGetLastError() == WSAEWOULDBLOCK) return;
        else { closesocket(sock); sock = INVALID_SOCKET; up = false; retry = 60; say("Lost the Archipelago client"); return; }
    }
}

// ---- moves ----
enum Move { TRIPLE, LONGJUMP, BACKFLIP, SIDEFLIP, WALLKICK, DIVE, POUND, PUNCH, KICK, CLIMB, LEDGE, FLUTTER, TONGUE };
static bool can(void *pl, Move m) {
    if (!active() || !st.moverando) return true;
    int c = at<u32>(pl, 8) & 0xff;                 // param1: the character being played (hats included)
    return c > 3 || (st.moves[c] >> m & 1);
}
static void *S_walk, *S_jump, *S_fall, *S_side, *S_back, *S_long, *S_punch, *S_pound, *S_dive, *S_sweep, *S_slide, *S_wall, *S_hang, *S_yoshi, *S_swallow, *S_wind, *S_fly, *S_grate, *S_talk, *S_wait;
static bool denied;     // a move was refused: undo what the game did to the player before asking for the state
static int(__fastcall *o_change)(void *, int, void *);
static int __fastcall h_change(void *pl, int, void *s) {
    void *cur = at<void *>(pl, 0x370);
    if (s == S_side && !can(pl, SIDEFLIP) || s == S_back && !can(pl, BACKFLIP) || s == S_long && !can(pl, LONGJUMP)) s = S_jump;
    else if (s == S_wall && !can(pl, WALLKICK)) { at<int>(pl, 0x98) = -0x12000; s = S_fall; }   // bounce off like the other characters
    else if (s == S_hang && !can(pl, LEDGE)) s = S_fall;
    else if (s == S_punch && !can(pl, PUNCH) || (s == S_sweep || s == S_slide) && !can(pl, KICK) || s == S_pound && !can(pl, POUND)
        || s == S_dive && cur != S_wind && cur != S_fly && !can(pl, DIVE)            // those two land in the dive slide
        || s == S_yoshi && cur != S_yoshi && cur != S_swallow && !at<void *>(pl, 0x360) && !can(pl, TONGUE)
        || s == S_grate && !can(pl, CLIMB)) { denied = true; return 0; }
    if (s == S_jump && !can(pl, TRIPLE)) at<u16>(pl, 0x6a8) = 0;    // combo timer: without it every jump is a first one, so no double jump either
    return o_change(pl, 0, s);
}
// The ledge search itself moves the player onto the ledge, so it must not run at all. (Its caller TryGrabLedge is inlined: hooking that does nothing.)
static int(__fastcall *o_ledge)(void *, int, int, int);
static int __fastcall h_ledge(void *p, int, int y, int behind) { return can(p, LEDGE) ? o_ledge(p, 0, y, behind) : 0; }
// The ceiling check also does head bumps and hits blocks from below, so it must always run. A refused grate is a plain ceiling.
static int(__fastcall *o_grate)(void *, int);
static int __fastcall h_grate(void *p, int) {
    int &y = at<int>(p, 0x60), was = y; denied = false;
    int r = o_grate(p, 0); if (!denied) return r;
    int gap = y + 0x78000 - was; y = was; denied = false;          // the game hung us 120 below the grate
    if (gap < 0x8c000) { at<int>(p, 0xa8) = -0x1000; at<u8>(p, 0x6e9) |= 8; }
    return 0;
}
// Attack buttons turn the player around (side flip, backflip) or speed them up (dive) before the state change.
static int guarded(int(__fastcall *f)(void *, int), void *p) {
    void *cur = at<void *>(p, 0x370); s16 face = at<s16>(p, 0x8e), dir = at<s16>(p, 0x94); int speed = at<int>(p, 0x98);
    bool outer = denied; denied = false;
    int r = f(p, 0);
    if (denied && at<void *>(p, 0x370) == cur) { at<s16>(p, 0x8e) = face; at<s16>(p, 0x94) = dir; at<int>(p, 0x98) = speed; r = 0; }
    denied |= outer; return r;
}
static int(__fastcall *o_attack)(void *, int); static int __fastcall h_attack(void *p, int) { return guarded(o_attack, p); }
static int(__fastcall *o_aircancel)(void *, int); static int __fastcall h_aircancel(void *p, int) { return guarded(o_aircancel, p); }
static int(__fastcall *o_flip)(void *, int); static int __fastcall h_flip(void *p, int) { guarded(o_flip, p); return 1; }   // always 1 in the game
// Pounding pops the balloon first, so hide the button.
static u8 *pads, *padSlot; static int(__fastcall *o_balloon)(void *, int);
static int __fastcall h_balloon(void *p, int) {
    u16 &pressed = *(u16 *)(pads + *padSlot * 24 + 6), was = pressed;
    if (!can(p, POUND)) pressed &= ~0x400;
    int r = o_balloon(p, 0); pressed = was; return r;
}
static int(__fastcall *o_climb)(void *, int, void *); static int __fastcall h_climb(void *p, int, void *c) { return can(p, CLIMB) ? o_climb(p, 0, c) : 0; }
static void(__fastcall *o_flutter)(void *, int);
static void __fastcall h_flutter(void *p, int) { if (!can(p, FLUTTER)) at<u8>(p, 0x6e5) = 0; o_flutter(p, 0); }   // mStateWork arms the flutter

// ---- stars, keys, cannons, minigames, blocks ----
// The last door and the endless stairs compare against a literal 80, so inside them
// the count is mapped to 80 or at most 79 for the configured cost.
static bool final80;
static u8(*o_numstars)();
static u8 h_numstars() {
    if (!active()) return o_numstars();
    if (final80) return u8(st.stars >= st.gate[3] ? 80 : st.stars < 79 ? st.stars : 79);
    return u8(st.stars > 255 ? 255 : st.stars);
}
static int(__fastcall *o_stairs)(void *, int); static int __fastcall h_stairs(void *p, int) { final80 = true; int r = o_stairs(p, 0); final80 = false; return r; }
static int(__fastcall *o_stairbgm)(void *, int); static int __fastcall h_stairbgm(void *p, int) { final80 = true; int r = o_stairbgm(p, 0); final80 = false; return r; }
static bool(__fastcall *o_gate)(void *, int, void *);
static bool __fastcall h_gate(void *g, int, void *pl) { final80 = at<u32>(g, 8) == 3; bool r = o_gate(g, 0, pl); final80 = false; return r; }
static void(__fastcall *o_key)(void *, int, void *);
static void __fastcall h_key(void *k, int e, void *pl) {
    int kind = at<u32>(k, 8) & 7; o_key(k, e, pl);
    if (active() && kind <= 4) check(LOC_KEY + kind);
}
static void(__fastcall *o_last)(void *, int, void *);
static void __fastcall h_last(void *k, int e, void *pl) { if (active()) { won = true; tx("GOAL"); } o_last(k, e, pl); }
static bool inLid;
static int(*o_cannon)();
static int h_cannon() {       // the lid asks "is it open?" (owned); the buddy asks "did we talk?" (checked)
    int c = course(); return active() && st.cannonsanity && inLid && c >= 0 ? st.cannons >> c & 1 : o_cannon();
}
static int(__fastcall *o_lidinit)(void *, int);
static int __fastcall h_lidinit(void *p, int) { inLid = true; int r = o_lidinit(p, 0); inLid = false; return r; }
static int(*o_mg)(int); static int h_mg(int n) { return active() && st.minigamekeys && n >= 0 && n < 28 ? st.minigames >> n & 1 : o_mg(n); }
static int(*o_silver)();
static int h_silver() {      // the reward star appears at 5; with silversanity that means 5 received
    int c = course(); if (!active() || !st.silversanity || c < 0) return o_silver();
    return st.silver[c] >= 5 ? 5 : 0;
}
static void(__fastcall *o_1up)(void *, int);
static void __fastcall h_1up(void *b, int e) {
    int x = at<int>(b, 0x5c) >> 12, z = at<int>(b, 0x64) >> 12;
    for (auto &k : BLOCKS) if (k.sub == *subl && abs(k.x - x) < 8 && abs(k.z - z) < 8 && active()) { check(LOC_BLOCK + k.id); break; }
    o_1up(b, e);
}

static void oneup(void *m) {  // types 3, 5 and 7 are the placed ones; the rest are triggers, runaways or came out of a block
    int x = at<int>(m, 0x378) >> 12, z = at<int>(m, 0x380) >> 12, t = at<int>(m, 0x384);
    if (!active() || at<u16>(m, 0xc) != 276 || t != 3 && t != 5 && t != 7) return;
    for (auto &k : ONEUPS) if (k.sub == *subl && abs(k.x - x) < 8 && abs(k.z - z) < 8) check(LOC_ONEUP + k.id);
}
static void(__fastcall *o_uptouch)(void *, int);
static void __fastcall h_uptouch(void *m, int) { if (at<u32>(m, 0x134) && at<u32>(m, 0x130) & 0x400000) oneup(m); o_uptouch(m, 0); }  // same test as the game's
static void(__fastcall *o_upegg)(void *, int, void *);
static void __fastcall h_upegg(void *m, int, void *pl) { oneup(m); o_upegg(m, 0, pl); }

// ---- entrances ----
// Every way into a course or secret is a LoadLevel call with the target's first sublevel, which also remembers where to return to.
// st.entr maps that sublevel to the one to load instead. Two entrances are not in the castle: 46 (in Big Boo's Haunt) and 33 (in Hazy Maze Cave).
static s8 *nextSub; static u8 *nextEnt, *clockSet; static int cameSub, cameEnt, clockWant = -1; static bool viaBoo; static s8 *retSub; static u8 *retEnt, *gameOver;
static void wayBack(int c) {
    if (viaBoo && c != 4) { *nextSub = 12; *nextEnt = 4; }
    else if (cameSub) { *nextSub = s8(cameSub); *nextEnt = u8(cameEnt); }
    LOG("left %d to %d, entrance %d", *subl, *nextSub, *nextEnt);
}
// The pause menu's Exit Course does not use SetNextLevel: the port looks up the normal way out and loads it.
static bool exiting; static int(*o_exit)(); static int h_exit() { exiting = true; int r = o_exit(); exiting = false; return r; }
static void (*o_goto)(int, u32, int, u32, s8);
static void h_goto(int sub, u32 ent, int star, u32 mode, s8 ret) {
    int c = course(); bool shuffled = active() && st.shuffle;
    // Ways out: the menu, and falling or swimming out of a level into the castle grounds (entrances 6 to 10 there).
    bool out = shuffled && c >= 0 && c != 29 && ret < 0 && (exiting || sub == 1 && ent >= 6 && ent <= 10);
    if (shuffled && sub > 0 && sub < 52 && ent == 0 && (c == 29 && ret >= 0 || c == 4 && sub == 46 || c == 5 && sub == 33)) {
        if (c == 29) { cameSub = *subl; cameEnt = u8(ret); }     // from Hazy Maze Cave you leave to wherever you entered the cave
        if (c != 5) viaBoo = c == 4;
        clockWant = -1;
        int to = st.entr[sub];
        if (to > 0 && to < 52 && to != sub) {
            static int visits;
            if (to == 27) { clockWant = visits++ & 1 ? 3 : 0; say(clockWant ? "The clock is stopped this visit" : "The clock runs slowly this visit (stopped next time)"); }
            LOG("entrance %d leads to %d", sub, to); sub = to;
        }
    } else if (active() && c == 29 && ret >= 0) { cameSub = 0; viaBoo = false; clockWant = -1; }   // the slide's back door
    o_goto(sub, ent, star, mode, ret);
    if (out) wayBack(c);
}
static void (*o_leave)(int);
static void h_leave(int how) {   // many levels have a fixed way out; send the player back to the entrance used instead
    int c = course(); bool pending = *nextSub >= 0; o_leave(how);
    if (how == 2 && !pending && active()) died();
    if (!active() || !st.shuffle || c < 0 || c == 29 || *nextSub < 0 || *nextSub > 51 || LEVEL_OF[*nextSub] == c) return;   // boss room -> its level
    wayBack(c);
}
// The star select only offers collected stars and the first missing one. Offer all seven, so no check depends on another.
static int(__fastcall *o_starsel)(void *, int);
static int __fastcall h_starsel(void *p, int) {
    int r = o_starsel(p, 0), c = *nextSub >= 0 && *nextSub < 52 ? LEVEL_OF[*nextSub] : -1;
    if (active() && c >= 0 && c < 15) {
        at<u8>(p, 0x114) = 7; at<u8>(p, 0x131) = 0x7f;
        for (int i = 0; i < 7; ++i) at<u8>(p, 0x11a + i) = u8(23 + 35 * i);
    }
    return r;
}

// The port's own character row on the star select always ends its list with Yoshi, whatever the save says.
static int *stripIds, *stripCount;
static void (*o_strip)(int);
static void h_strip(int page) {
    if (active() && !(st.chars & 8) && *stripCount > 1 && stripIds[*stripCount - 1] == 3) --*stripCount;
    o_strip(page);
}
// ---- hats ----
static bool hatLocked(int who) {
    int c = course(); return active() && st.capsanity && who >= 0 && who < 3 && c >= 0 && who != save->character && !(st.caps[who] >> c & 1);
}
// A locked hat is invisible and cannot be touched or eaten; it appears the moment its item arrives.
static int(__fastcall *o_caprender)(void *, int);
static int __fastcall h_caprender(void *c, int) { return hatLocked(at<int>(c, 0x3f4)) ? 1 : o_caprender(c, 0); }
static void(__fastcall *o_captouch)(void *, int);                
static void __fastcall h_captouch(void *c, int) { if (!hatLocked(at<int>(c, 0x3f4))) o_captouch(c, 0); }
static void(__fastcall *o_capegg)(void *, int, void *);
static void __fastcall h_capegg(void *c, int, void *pl) { if (!hatLocked(at<int>(c, 0x3f4))) o_capegg(c, 0, pl); }
// ---- per frame ----
static const int gateStride = 6; static Gate *gates; static void selftest(void *); static u8 *capRequest, *body; static int lastSub = -1, lastCh = -1, peakSilver;
static void reconcile() {
    Save &s = *save;
    // Skip the castle-entry prologue: intro seen, front-door key held and used.
    s.flags2 |= 0x80 | 0x20000; s.flags1 |= 0x40 | 0x2000;
    // Keys/characters: key bit (2<<k), door-used bit (0x100<<k), unlocked bit.
    for (int k = 0; k < 5; ++k) {
        // Dire, Dire Docks removes the submarine once this bit is set. That must follow
        // beating Fire Sea (the location), not owning the item, or star 1 could vanish.
        bool own = k == 1 && *subl == 18 ? st.keydone >> 1 & 1 || sent[LOC_KEY + 1] : k < KEY_FIRST_CHAR ? st.keys >> k & 1 : st.chars >> (k - KEY_FIRST_CHAR) & 1;
        u32 bits = k < KEY_FIRST_CHAR ? 2u << k : (2u << k) | (0x100u << k);
        if (own) s.flags1 |= bits; else s.flags1 &= ~((2u << k) | (0x100u << k));
    }
    s.flags2 = (s.flags2 & ~15u) | (st.chars & 15);
    // Checked locations live in the save; the server's copy repairs a lost save.
    for (int c = 0; c < COURSES; ++c) {
        s.stars[c] |= u8(st.checked[c]);
        for (int b = 0; b < 8; ++b) if (s.stars[c] >> b & 1) check(LOC_STAR + c * 8 + b);
        if (c < 15 && s.cannons >> c & 1) check(LOC_CANNON + c);
    }
    if (s.cannons >> 26 & 1) check(LOC_CANNON + 26);
    for (int i = 0; i < 28; ++i) if (s.rabbits >> i & 1) check(LOC_RABBIT + i);
    if (st.switchrando) {
        // Inside the switch palace the bit is the physical switch until it has been pressed (level() clears it).
        if (*subl == 31 && !st.swdone && !sent[LOC_SWITCH]) { if (s.flags1 >> 31) check(LOC_SWITCH); }
        if (*subl != 31 || st.swdone || sent[LOC_SWITCH]) s.flags1 = (s.flags1 & 0x7fffffff) | u32(st.sw) << 31;
    }
    for (int i = 0; i < 3; ++i) ((u8 *)gates)[gateStride * i] = u8(st.gate[i] == 80 ? 79 : st.gate[i]);   // 80 marks the last door
}
#ifdef AP_SELFTEST
static void warptest();
#endif
static void frame(void *) {
    net();
    static bool over; if (*gameOver && !over && active()) died();       // losing the last life goes to the game over screen, not through SetNextLevel
    over = *gameOver;
#ifdef AP_SELFTEST
    if (getenv("AP_WARP")) warptest();
#endif
    if (!active()) return;
    int sub = *subl, c = course(); void *pl = players[0];
    if (sub < 1 || !pl || !inStage()) return;
    reconcile();
#ifdef AP_SELFTEST
    if (!getenv("AP_WARP")) selftest(pl);
#endif
    int n = stageStars[0]; if (sub != lastSub || !n) peakSilver = 0;
    if (st.silversanity && c >= 0) while (peakSilver < n && peakSilver < 5) check(LOC_SILVER + c * 8 + peakSilver++);
    void *state = at<void *>(pl, 0x370); bool idle = state == S_walk || state == S_wait;
    if (!(st.chars >> save->character & 1) && state != S_talk) {      // (cutting off a conversation leaves its music on) started as, or switched to, someone not owned
        save->character = u8(st.chars >> st.start & 1 ? st.start : 3);
        LOG("character not owned; reloading as %d", save->character); A->level_load(A, sub, 0, *starId ? *starId : 1); return;
    }
    if (wantLives && idle) { int l = *lives + wantLives; *lives = s8(l > 99 ? 99 : l); wantLives = 0; }     // loading a file resets them, so not before
    if (wantKill && --wantKill && idle && *nextSub < 0) { wantKill = 0; linkKill = true; killPlayer(); }
    if (sub != lastSub || save->character != lastCh) { tx("AT %d %d", sub, save->character); lastSub = sub; lastCh = save->character; }
}
static void level(int, void *) { lastSub = -1; }          // runs after the objects exist
static void (*o_load)(void *, u32, void *);
static void h_load(void *ovl, u32 ent, void *kc) {          // runs before: actors read these bits as they spawn
    // The game clears this per level, the port not after a game over. While it is set, A and B close no message and pausing is off.
    if (*gameMode == 0) *gameOver = 0;
    if (active()) {
        int c = course(); if (c == 4) viaBoo = false;
        if (st.shuffle && cameSub && c >= 0 && c != 29 && *retSub < 0) { *retSub = s8(cameSub); *retEnt = u8(cameEnt); }    // back in Big Boo's Haunt: Exit Course needs it
        if (*subl == 31 && st.switchrando && !st.swdone && !sent[LOC_SWITCH]) save->flags1 &= 0x7fffffff;
        // body: who the player spawns as. It differs from the save's character when wearing a hat, which Yoshi never is.
        if (!(st.chars >> save->character & 1)) body[0] = save->character = u8(st.chars >> st.start & 1 ? st.start : 3);
        if (body[0] == 3 && !(st.chars & 8)) body[0] = save->character;
        reconcile();
        if (*subl == 27 && clockWant >= 0) *clockSet = u8(clockWant);
        if (*subl == 21 && *clockSet > 2) *clockSet = 2;     // the same byte is Wet-Dry World's water level
        // The game only puts out hats of characters you have unlocked. Here the hat item decides, so ask for all of them.
        for (int i = 0; i < 3; ++i) capRequest[i] |= 0x10;
    }
    o_load(ovl, ent, kc);
}

#ifdef AP_SELFTEST   // build with EXTRA=/DAP_SELFTEST: request each move in a live level and log the state we land in
static void selftest(void *pl) {
    static void *star; static int t, i;
    if (i > 14 && star) { int k = t % 30; BYTE vk = t / 30 % 2 ? VK_SPACE : 'X'; if (k == 0) keybd_event(vk, BYTE(MapVirtualKeyA(vk, 0)), 0, 0); if (k == 6) keybd_event(vk, BYTE(MapVirtualKeyA(vk, 0)), KEYEVENTF_KEYUP, 0); }
    if (t == 190) { u8 *d = (u8 *)A->symbol(A, "_gCapIconDispatchFlags"); LOG("selftest: sublevel %d body %d hats out: M%d L%d W%d (request %x %x %x)", *subl, at<u32>(pl, 8) & 0xff, (d[0] & 3) != 0, (d[1] & 3) != 0, (d[2] & 3) != 0, capRequest[0], capRequest[1], capRequest[2]); }
    if (++t % 40 || t < 200) return;
    static struct { const char *n; void **s; } M[] = {{"sideflip", &S_side}, {"backflip", &S_back}, {"longjump", &S_long}, {"punch", &S_punch},
        {"pound", &S_pound}, {"dive", &S_dive}, {"sweep", &S_sweep}, {"slidekick", &S_slide}, {"wallslide", &S_wall}, {"tongue", &S_yoshi}};
    if (i >= 10) { if (i++ == 10) { LOG("selftest: silver=%d numstars=%d cannon=%d mg0=%d gate0=%d", ((int(*)())A->symbol(A, "_NumVsStarsObtained"))(),
        ((u8(*)())A->symbol(A, "?NumStars@@YAEXZ"))(), ((int(*)())A->symbol(A, "_IsCannonOpenInCurLevel"))(), ((int(*)(int))A->symbol(A, "?func_02013638@@YAHH@Z"))(0), *(u8 *)gates); if (getenv("AP_STAR")) { void *p = &at<int>(pl, 0x5c); float v[3]; for (int k = 0; k < 3; ++k) v[k] = ((int *)p)[k] / 4096.f; star = A->actor_spawn(A, 0xb2, atoi(getenv("AP_STAR")), v, 0); LOG("selftest: star %p", star); } else wantKill = 600; }
        else if (i == 13 && star) LOG("selftest: Collect -> %d", ((int(__fastcall *)(void *, int, void *))A->symbol(A, "?Collect@daStar_c@@QAEHPAX@Z"))(star, 0, pl));
        else if (i % 3 == 0) { void *q = at<void *>(pl, 0x370); LOG("selftest: sublevel %d state %s", *subl, q == S_walk ? "walk" : q == S_jump || q == S_fall ? "jump/fall" : q == S_punch ? "punch" : q == A->symbol(A, "_data_ov002_0211022c") ? "NO CONTROL" : q == A->symbol(A, "__ZN7daPly_c7ST_WAITE") ? "idle" : "other"); }; return; }
    auto change = (int(__fastcall *)(void *, int, void *))A->symbol(A, "?ChangeState@daPly_c@@QAEHAAUState@1@@Z");
    change(pl, 0, S_walk); change(pl, 0, *M[i].s); void *r = at<void *>(pl, 0x370);
    if (!i) for (int from = 0; from < 2; ++from) {      // jump again right after landing a first, then a second jump
        change(pl, 0, S_walk); at<u8>(pl, 0x6e1) = u8(from); at<u16>(pl, 0x6a8) = 8; at<int>(pl, 0x98) = 40 << 12; change(pl, 0, S_jump);
        LOG("selftest: combo jump %d -> stage %d", from + 2, at<u8>(pl, 0x6e1));
    }
    LOG("selftest: %s -> %s", M[i].n, r == *M[i].s ? "done" : r == S_jump ? "plain jump" : r == S_fall ? "fall" : r == S_walk ? "ignored" : "other");
    change(pl, 0, S_walk); ++i;
}
#endif
#ifdef AP_SELFTEST   // AP_WARP=6,8_x_7,7_p-2350,0,-4050_x: use an entrance (sublevel,return id), x = leave, p = stand there (4th number: facing),
                     // m = the pause menu's Exit Course, e1,7 = walk out to an entrance, d = die, k = game over, q = quit to the title
static void warptest() {
    static int lastScene = -1; int sc = *scene ? at<u16>(*scene, 0xc) : -2; if (sc != lastScene) LOG("warptest: scene %d, lives %d", sc, *lives); lastScene = sc;
    static int t, was = -9; static const char *p = getenv("AP_WARP"); void *pl = players[0]; int s = *subl, v[3] = {}, face = -1; ++t;
    if (s != was) { LOG("warptest: now in sublevel %d (entrance %d, clock %d, act %d)", s, *(u8 *)A->symbol(A, "_gCurrentEntranceId"), *clockSet, *starId); was = s; t = 0; }
    if (pl) {                                                    // conversations: log every change of state
        static int seen = -1; auto g = [](const char *n) { return A->symbol(A, n); };
        bool talk = at<void *>(pl, 0x370) == g("_data_ov002_0211046c"); u8 *cam = *(u8 **)g("_gCamera");
        int now = !talk ? 0 : 1 | at<u8>(pl, 0x6e3) << 4 | *(u8 *)g("_data_0209d660") << 8 | *(u8 *)g("_data_0209d6bc") << 12 | *(u8 *)g("_data_0209d670") << 16 | (*(int *)(cam + 0x154) >> 15 & 1) << 20;
        if (now != seen || talk && t % 100 == 0) { seen = now; LOG("warptest: talk %d step %d open %d page %d closing %d cam %x music %x sub %x id %d ctrl %d screens %x mask %x", talk, at<u8>(pl, 0x6e3), *(u8 *)g("_data_0209d660"), *(u8 *)g("_data_0209d6bc"),
            *(u8 *)g("_data_0209d670"), cam ? *(int *)(cam + 0x154) : 0, *(int *)g("_gMusicVolume"), *(int *)g("_gSubVolume"), *(int *)g("_gSubSoundID"), save->ctrl, *(u8 *)g("?gGamePaused@@3EA") | *(u8 *)g("_data_0209f20c") << 4 | *(u8 *)g("?gVsExitScreenActive@@3EA") << 8 | *(u8 *)g("_data_0209f204") << 12, *(u32 *)g("_gNextActorUpdateMask")); }
    }
    int k = t % 30; BYTE vk = t / 30 % 2 ? VK_SPACE : 'X';       // keep confirming menus
    if (k == 0 && (!getenv("AP_CALM") || !inStage() || pl && at<void *>(pl, 0x370) == S_talk)) keybd_event(vk, BYTE(MapVirtualKeyA(vk, 0)), 0, 0);   // AP_CALM: only in menus and conversations
    if (k == 6) keybd_event(vk, BYTE(MapVirtualKeyA(vk, 0)), KEYEVENTF_KEYUP, 0);
    if (!*p && t > 400 && getenv("AP_EXIT")) TerminateProcess(GetCurrentProcess(), 0);      // script done: end the run early
    if (!pl || !active() || !inStage() || t < 100 || *nextSub >= 0 || !*p) return;
    if (*p == 'p') { sscanf(p + 1, "%d,%d,%d,%d", v, v + 1, v + 2, &face); if (face >= 0) at<s16>(pl, 0x8e) = s16(face); for (int i = 0; i < 3; ++i) (&at<int>(pl, 0x5c))[i] = v[i] * 4096; if (t < 200) return; }
    else if (*p == 'd') { LOG("warptest: die with %d lives", *lives); killPlayer(); }
    else if (*p == 'm') { LOG("warptest: Exit Course"); if (!(*(int (**)())A->symbol(A, "_port_exit_course_hook"))()) ((void (*)(int, u32, u32, u32))A->symbol(A, "_LoadLevelNoReturn"))(2, 0, -1, 0); }
    else if (*p == 'e') { sscanf(p + 1, "%d,%d", v, v + 1); LOG("warptest: walk out to %d", v[0]); ((void (*)(int, u32, int, u32, s8))A->symbol(A, "?LoadLevel@@YAXHIHIC@Z"))(v[0], v[1], -1, 0, -1); }
    else if (*p == 'k' || *p == 'q') {                           // k = lose the last life, q = quit to the title
        LOG("warptest: %s", *p == 'k' ? "game over" : "quit");
        if (*p == 'k') { *lives = 0; killPlayer(); } else ((void (*)(u32, u32, u16))A->symbol(A, "?StartSceneFade@dScene_c@@SAXIIG@Z"))(1, 0, 0);
    }
    else if (*p == 'x') ((void (*)(int))A->symbol(A, "?SetNextLevel@@YAXH@Z"))(1);
    else { sscanf(p, "%d,%d", v, v + 1); LOG("warptest: entrance %d", v[0]); ((void (*)(int, u32, int, u32, s8))A->symbol(A, "?LoadLevel@@YAXHIHIC@Z"))(v[0], 0, -1, 0, s8(v[1])); }
    t = 0; while (*p && *p != '_') ++p; if (*p) ++p;
}
#endif
static void draw(const SM64DSDraw *d, void *) {
    int y = d->h - 14;
    for (int i = 3; i >= 0; --i) {
        if (toastT[i] <= 0) continue;
        --toastT[i]; y -= 12;
        d->text(d, 7, y + 1, 1, 0xff000000, toast[i]); d->text(d, 6, y, 1, 0xffffffff, toast[i]);
    }
}

// ---- setup ----
static int missing;
static void *sym(const char *n) { void *p = A->symbol(A, n); if (!p) { ++missing; LOG("missing symbol %s", n); } return p; }
template <class F> static void hook(const char *n, void *h, F *o) {
    void *t = sym(n); if (t && !hook_install(t, h, (void **)o)) { ++missing; LOG("cannot hook %s", n); }
}
extern "C" __declspec(dllexport) int sm64ds_mod_main(const SM64DSModApi *a) {
    A = a; if (a->version < 3 || a->size < 0xa0) return 1;
    char b[16]; if (GetEnvironmentVariableA("SM64DS_AP_PORT", b, 16)) port = atoi(b);
    if (!port) { LOG("not started from the Archipelago launcher: playing the plain game"); return 0; }
    save = (Save *)sym("_data_0209caa0"); subl = (s8 *)sym("_gCurrentSublevel"); gameMode = (u8 *)sym("_gGameMode");
    lives = (s8 *)sym("_gNumLives"); players = (void **)sym("_gPlayers"); stageStars = (s8 *)sym("_gNumStageStars");
    nextSub = (s8 *)sym("_gNextSublevel"); nextEnt = (u8 *)sym("_sNextEntranceId"); clockSet = (u8 *)sym("_data_0209f2c0");
    retSub = (s8 *)sym("_gReturnSublevel"); retEnt = (u8 *)sym("_gReturnEntranceId"); gameOver = (u8 *)sym("_data_0209f204");
    scene = (void **)sym("_gCurrentScene"); S_wait = sym("__ZN7daPly_c7ST_WAITE");
    starId = (u8 *)sym("_gCurrentStarId"); killPlayer = (void (*)())sym("_KillPlayer");
    gates = (Gate *)sym("?data_ov100_02148390@@3PAUdaStarGateInfo@@A");
    struct { void **p; const char *n; } S[] = {
        {&S_walk, "0211013c"}, {&S_jump, "0211019c"}, {&S_fall, "021101b4"}, {&S_side, "021101e4"}, {&S_back, "0211052c"}, {&S_long, "0211055c"},
        {&S_punch, "02110574"}, {&S_pound, "021105a4"}, {&S_dive, "021105bc"}, {&S_sweep, "0211061c"}, {&S_slide, "02110634"},
        {&S_wall, "021103ac"}, {&S_hang, "0210ffec"}, {&S_yoshi, "02110034"}, {&S_swallow, "0211004c"}, {&S_wind, "02110274"},
        {&S_fly, "02110214"}, {&S_grate, "0211001c"}, {&S_talk, "0211046c"}};
    for (auto &x : S) { char n[40]; snprintf(n, 40, "_data_ov002_%s", x.n); *x.p = sym(n); }
    if (missing) { LOG("this game version is not supported by this Archipelago mod"); return 2; }
    hook("?ChangeState@daPly_c@@QAEHAAUState@1@@Z", (void *)h_change, &o_change);
    hook("?LoadClsnAndObjects@dScStage_c@@SAXAAULVL_Overlay@@IAAUdBgW_Kc@@@Z", (void *)h_load, &o_load);
    pads = (u8 *)sym("_data_0209f498"); padSlot = (u8 *)sym("_gActivePlayerSlot");
    hook("?func_ov002_020d0178@daPly_c@@QAEHHH@Z", (void *)h_ledge, &o_ledge);
    hook("?func_ov002_020dde74@daPly_c@@QAEHXZ", (void *)h_attack, &o_attack);
    hook("?func_ov002_020e2664@daPly_c@@QAEHXZ", (void *)h_aircancel, &o_aircancel);
    hook("?St_SideFlip_Main@daPly_c@@QAEHXZ", (void *)h_flip, &o_flip);
    hook("?St_Balloon_Main@daPly_c@@QAEHXZ", (void *)h_balloon, &o_balloon);
    hook("?func_ov002_020cef84@daPly_c@@QAEHXZ", (void *)h_grate, &o_grate);
    hook("?StartClimb@daPly_c@@QAEHPAUdCc_c@@@Z", (void *)h_climb, &o_climb);
    hook("?func_ov002_020e1c20@daPly_c@@QAEXXZ", (void *)h_flutter, &o_flutter);
    hook("?NumStars@@YAEXZ", (void *)h_numstars, &o_numstars);
    hook("?func_ov002_020c0fb4@daPly_c@@QAEHXZ", (void *)h_stairs, &o_stairs);
    hook("?Behavior@daMugenBGM_c@@UAEHXZ", (void *)h_stairbgm, &o_stairbgm);
    hook("?St_Wait_Main@daStarGate_c@@QAE_NPAUdaPly_c@@@Z", (void *)h_gate, &o_gate);
    hook("?func_ov089_02131df4@daObjKey_c@@QAEXAAUdaPly_c@@@Z", (void *)h_key, &o_key);
    hook("?func_ov089_02131dcc@daObjKey_c@@QAEXAAUdaPly_c@@@Z", (void *)h_last, &o_last);
    hook("_IsCannonOpenInCurLevel", (void *)h_cannon, &o_cannon);
    hook("?InitResources@daObjCannonShutter_c@@UAEHXZ", (void *)h_lidinit, &o_lidinit);
    hook("?func_02013638@@YAHH@Z", (void *)h_mg, &o_mg);
    hook("_NumVsStarsObtained", (void *)h_silver, &o_silver);
    hook("?SpawnPrize1Up@daObjHatenaBlock_c@@QAEXXZ", (void *)h_1up, &o_1up);
    hook("?Render@daObjMarioCap_c@@UAEHXZ", (void *)h_caprender, &o_caprender);
    hook("?CheckTouch@daObjMarioCap_c@@QAEXXZ", (void *)h_captouch, &o_captouch);
    hook("?OnTurnIntoEgg@daObjMarioCap_c@@UAEXAAUdaPly_c@@@Z", (void *)h_capegg, &o_capegg);
    hook("?CollectOnTouch@da1up_c@@QAEXXZ", (void *)h_uptouch, &o_uptouch);
    hook("?OnTurnIntoEgg@da1up_c@@UAEXAAUdaPly_c@@@Z", (void *)h_upegg, &o_upegg);
    hook("?LoadLevel@@YAXHIHIC@Z", (void *)h_goto, &o_goto);
    hook("?SetNextLevel@@YAXH@Z", (void *)h_leave, &o_leave);
    hook("?exit_course_hook@?A0x0634a3af@@YAHXZ", (void *)h_exit, &o_exit);
    hook("?InitResources@dScStarSel_c@@UAEHXZ", (void *)h_starsel, &o_starsel);
    capRequest = (u8 *)sym("_gCapIconRequestFlags"); body = (u8 *)sym("_data_02092128");
    stripIds = (int *)sym("?g_rom@?A0x85c5d064@@3PAHA"); stripCount = (int *)sym("?g_nrom@?A0x85c5d064@@3HA");
    hook("?build_page@?A0x85c5d064@@YAXH@Z", (void *)h_strip, &o_strip);
    if (missing) { LOG("this game version is not supported by this Archipelago mod"); return 3; }
    WSADATA w; WSAStartup(0x202, &w);
    a->on_frame(a, frame, 0); a->on_level_load(a, level, 0); a->on_draw(a, draw, 0);
    LOG("Archipelago mod ready on game %s, client port %d", a->game_version, port);
    return 0;
}
