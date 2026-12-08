// Minimal x86-32 inline detours. Refuses any prologue it cannot decode.
#pragma once
#include <windows.h>
#include <stdint.h>
#include <string.h>

static int x86_len(const uint8_t *p) {
    const uint8_t *s = p; bool op16 = false;
    while (*p == 0x66 || *p == 0xF3 || *p == 0xF2) { op16 |= *p == 0x66; ++p; }
    uint8_t o = *p++; int imm = 0; bool modrm = false;
    const int iz = op16 ? 2 : 4;
    if (o == 0x0F) {
        o = *p++;
        if ((o & 0xF0) == 0x80) return 0;                         // jcc rel32: not relocated
        if (o == 0xB6 || o == 0xB7 || o == 0xBE || o == 0xBF || o == 0x10 || o == 0x11 || o == 0x57 || o == 0x1F ||
            o == 0xAF || (o & 0xF0) == 0x40 || (o & 0xF0) == 0x90) modrm = true;
        else return 0;
    } else if (o < 0x40) {
        switch (o & 7) { case 0: case 1: case 2: case 3: modrm = true; break;
            case 4: imm = 1; break; case 5: imm = iz; break; default: return 0; }
    } else if (o < 0x60 || o == 0x90 || o == 0x99) {              // inc/dec/push/pop/nop/cdq
    } else if (o == 0x68) imm = iz;
    else if (o == 0x6A) imm = 1;
    else if (o == 0x80 || o == 0x83 || o == 0xC0 || o == 0xC1 || o == 0xC6 || o == 0x6B) modrm = true, imm = 1;
    else if (o == 0x81 || o == 0xC7 || o == 0x69) modrm = true, imm = iz;
    else if ((o >= 0x84 && o <= 0x8B) || o == 0x8D || (o >= 0xD0 && o <= 0xD3) || o == 0xFF) modrm = true;
    else if (o == 0xF6 || o == 0xF7) { modrm = true; if (((*p >> 3) & 7) < 2) imm = o == 0xF6 ? 1 : iz; }
    else if (o >= 0xA0 && o <= 0xA3) imm = 4;
    else if (o >= 0xB0 && o <= 0xB7) imm = 1;
    else if (o >= 0xB8 && o <= 0xBF) imm = iz;
    else if (o == 0xE8) imm = 4;
    else return 0;
    if (modrm) {
        uint8_t m = *p++; int mod = m >> 6, rm = m & 7;
        if (mod != 3) {
            if (rm == 4) { uint8_t sib = *p++; if (mod == 0 && (sib & 7) == 5) p += 4; }
            else if (mod == 0 && rm == 5) p += 4;
            if (mod == 1) p += 1; else if (mod == 2) p += 4;
        }
    }
    return int(p - s) + imm;
}

static bool hook_install(void *target, void *repl, void **orig) {
    static uint8_t *pool; static unsigned used;
    if (!pool) pool = (uint8_t *)VirtualAlloc(0, 0x2000, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
    uint8_t *t = (uint8_t *)target; int n = 0;
    if (!pool || !t || used + 48 > 0x2000) return false;
    while (n < 5) { int l = x86_len(t + n); if (!l) return false; n += l; }
    uint8_t *tr = pool + used; used += 48;
    memcpy(tr, t, n);
    for (int i = 0; i < n; i += x86_len(t + i))
        if (t[i] == 0xE8) *(int32_t *)(tr + i + 1) += int32_t(t - tr);
    tr[n] = 0xE9; *(int32_t *)(tr + n + 1) = int32_t((t + n) - (tr + n + 5));
    *orig = tr;                                                   // set before the jump goes live
    DWORD old;
    if (!VirtualProtect(t, n, PAGE_EXECUTE_READWRITE, &old)) return false;
    t[0] = 0xE9; *(int32_t *)(t + 1) = int32_t((uint8_t *)repl - (t + 5));
    for (int i = 5; i < n; ++i) t[i] = 0x90;
    VirtualProtect(t, n, old, &old);
    FlushInstructionCache(GetCurrentProcess(), t, n);
    return true;
}
