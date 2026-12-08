#!/usr/bin/env bash
# Cross-compile the mod DLL: clang-cl + lld-link + xwin (32-bit).
set -euo pipefail
cd "$(dirname "$0")"; X=${XWIN:-$HOME/.xwin}; mkdir -p ../build pkg/plugin
rm -f pkg/plugin/archipelago.dll
clang-cl --target=i686-pc-windows-msvc -fuse-ld=lld -nologo /O2 /GS- /EHs-c- /GR- /std:c++20 /MT /W3 -Wno-unused-function -Wno-logical-op-parentheses \
  /imsvc "$X/crt/include" /imsvc "$X/sdk/include/ucrt" /imsvc "$X/sdk/include/um" /imsvc "$X/sdk/include/shared" \
  ${EXTRA:-} /Fo../build/ /LD ${SRC:-src/ap.cpp} /Fe:../build/archipelago.dll \
  /link /libpath:"$X/crt/lib/x86" /libpath:"$X/sdk/lib/ucrt/x86" /libpath:"$X/sdk/lib/um/x86" ws2_32.lib user32.lib
cp ../build/archipelago.dll pkg/plugin/
