#!/bin/sh
# Builds the program and the library for every system that Linux can link for, into dist/.
# Needs clang-18, lld-18, gcc-aarch64-linux-gnu, mingw-w64-x86-64-dev, and zig 0.14.1 named in ZIG.
set -e
here=$(cd "$(dirname "$0")" && pwd); cd "$here/../blood"; out=$here/../dist; mkdir -p "$out"
make() { # target, program, library
    blood build --release --target "$1" -o "$out/$2"
    [ -z "$4" ] || export LIB="$4"
    blood build tez --release --target "$1" --emit cdylib -o "$out/$3"
}
old=$(mktemp -d); "$here/old-linux.sh" "$old"
(export BLOOD_CPU=x86-64-v2 BLOOD_CC="$old/x86_64-unknown-linux-gnu-clang"; make linux-x64 tez-linux-x64 libtez-linux-x64.so
clang-18 -O2 -shared -fPIC -fvisibility=hidden "$here/call/call.c" -o "$out/call-linux-x64.so")
(export BLOOD_CC="$old/aarch64-unknown-linux-gnu-clang"; make linux-arm64 tez-linux-arm64 libtez-linux-arm64.so
"$BLOOD_CC" -O2 -shared -fPIC -fvisibility=hidden -fuse-ld=lld "$here/call/call.c" -o "$out/call-linux-arm64.so")
p=$(mktemp -d); l=$(mktemp -d); "$here/windows/libs.sh" "$p" program; "$here/windows/libs.sh" "$l" library
(export LIB="$p"; make windows-x64 tez-windows-x64.exe tez-windows-x64.dll "$l"
{ echo 'LIBRARY python3.dll'; echo EXPORTS; echo 'PyExc_RuntimeError DATA'; grep -o 'FROM_PYTHON.* \**Py[A-Za-z]*_[A-Za-z0-9]*(' "$here/call/call.c" | grep -o 'Py[A-Za-z]*_[A-Za-z0-9]*($' | tr -d '('; } > "$l/py.def"
llvm-dlltool-18 -m i386:x86-64 -d "$l/py.def" -l "$l/python3.lib"
clang-18 --target=x86_64-pc-windows-msvc -O2 -c "$here/call/call.c" -o "$l/call.obj"
lld-link-18 /nologo /dll /noimplib "/libpath:$l" /out:"$out/call-windows-x64.pyd" "$l/call.obj" python3.lib msvcrt.lib vcruntime.lib ucrt.lib kernel32.lib)
