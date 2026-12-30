#!/bin/sh
# Makes the .lib files Blood asks for out of mingw-w64's, in the folder $1. $2 is `program` or `library`.
set -e
here=$(cd "$(dirname "$0")" && pwd); m=/usr/x86_64-w64-mingw32/lib
rm -rf "$1"; mkdir -p "$1"; cd "$1"
for l in kernel32 synchronization bcrypt ws2_32 advapi32 ntdll; do cp $m/lib$l.a $l.lib; done
cp $m/libucrtbase.a ucrt.lib
printf 'LIBRARY ucrtbase.dll\nEXPORTS\nmemcpy\nmemmove\nmemset\nmemcmp\nmemchr\nstrlen\n__C_specific_handler\n__intrinsic_setjmp\n' > v.def
llvm-dlltool-18 -m i386:x86-64 -d v.def -l vcruntime.lib
[ "$2" = program ] && p=-DPROGRAM || p=
clang-18 --target=x86_64-pc-windows-msvc -O2 -ffreestanding $p -c "$here/start.c" -o start.obj
clang-18 --target=x86_64-pc-windows-msvc -c "$here/chkstk.s" -o chkstk.obj
llvm-lib-18 /out:msvcrt.lib start.obj chkstk.obj
printf 'int legacy;' > l.c; clang-18 --target=x86_64-pc-windows-msvc -c l.c -o l.obj; llvm-lib-18 /out:legacy_stdio_definitions.lib l.obj
cp legacy_stdio_definitions.lib oldnames.lib
