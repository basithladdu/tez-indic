#!/bin/bash
# Makes, in DIR, a clang for each Linux that links for glibc 2.17 (2012), so that the builds also run on old systems.
# The stubs of that glibc come from zig: pip install ziglang==0.14.1. Usage: ZIG=path/to/zig old-linux.sh DIR
set -e
mkdir -p "$1"; dir=$(cd "$1" && pwd); export ZIG_GLOBAL_CACHE_DIR=$dir/zig ZIG_LOCAL_CACHE_DIR=$dir/zig
echo 'int main(void){return 0;}' > "$dir/a.c"
for m in x86_64 aarch64; do
    rm -rf "$dir/zig"; root=$dir/$m; lib=$root/usr/lib; mkdir -p "$lib"
    "$ZIG" cc -target $m-linux-gnu.2.17 -fPIE -pie "$dir/a.c" -o "$dir/a.out" -lpthread -ldl -lm -lrt
    stubs=$(dirname "$(find "$dir/zig/o" -name libc.so.6)")
    cp "$stubs"/*.so.* "$(find "$dir/zig/o" -name libc_nonshared.a)" "$(find "$dir/zig/o" -name Scrt1.o)" "$lib/"
    for l in m dl pthread rt util; do ln -sf "$(cd "$lib" && ls lib$l.so.*)" "$lib/lib$l.so"; done
    host=/usr/lib/$m-linux-gnu; [ -e $host/crti.o ] || host=/usr/$m-linux-gnu/lib
    cp $host/crti.o $host/crtn.o "$lib/"
    echo "GROUP ( libc.so.6 libc_nonshared.a AS_NEEDED ( libpthread.so.0 libdl.so.2 libm.so.6 librt.so.1 libld.so.2 ) )" > "$lib/libc.so"
    echo "GROUP ( -lgcc )" > "$lib/libgcc_s.so"  # nothing here unwinds, and the real one wants a new glibc
    gcc=$(ls -d /usr/lib/gcc/$m-linux-gnu/* /usr/lib/gcc-cross/$m-linux-gnu/* 2>/dev/null | sort -V | tail -1)
    cat > "$dir/$m-unknown-linux-gnu-clang" <<W
#!/bin/sh
exec /usr/bin/clang-18 --target=$m-unknown-linux-gnu --sysroot=$root --gcc-install-dir=$gcc -B$lib -L$lib "\$@"
W
    chmod +x "$dir/$m-unknown-linux-gnu-clang"
done
