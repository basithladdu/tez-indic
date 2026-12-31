#!/bin/bash
# Builds for both kinds of Mac on Linux, into dist/. zig 0.14.1, which carries stubs of Apple's system library, does the linking.
# Usage: ZIG=path/to/zig mac.sh, after pip install ziglang==0.14.1. Needs clang-18, and root for the Intel library.
set -e
here=$(cd "$(dirname "$0")" && pwd); cd "$here/../blood"; out=$here/../dist; mkdir -p "$out"
export MACOSX_DEPLOYMENT_TARGET=11.0 ZIG; dir=$(mktemp -d)
for m in aarch64 x86_64; do
    mkdir "$dir/$m"; cat > "$dir/$m/clang" <<W
#!/bin/bash
# clang compiles; zig links, without the options it doesn't know
case " \$* " in *" -c "*|*" --version "*|*" -E "*|*" -dumpmachine "*|*" -print-"*|*" -### "*) exec /usr/bin/clang-18 "\$@";; esac
a=(); drop=; held=
for x in "\$@"; do
    if [ "\$held" ]; then
        held=; [ "\$drop" ] && { drop=; continue; }
        case "\$x" in -cache_path_lto|-exported_symbols_list) drop=1;; *) a+=(-Xlinker "\$x");; esac; continue
    fi
    case "\$x" in
        -Xlinker) held=1;;
        --target=*|-fuse-ld=*|--ld-path=*|-mcpu=*|-march=*|-flto*|-Wl,-mllvm*) ;;
        *) a+=("\$x");;
    esac
done
exec "\$ZIG" cc -target $m-macos.11.0 "\${a[@]}"
W
    chmod +x "$dir/$m/clang"
    "$ZIG" cc -target $m-macos.11.0 -dynamiclib -undefined dynamic_lookup -O2 -fvisibility=hidden "$here/call/call.c" -o "$out/call-macos-$m.so"
done
# Blood wants these two tools from Apple; zig signs what it links for ARM itself, and Intel needs no signature
[ -e /usr/bin/codesign ] || ln -s /bin/true /usr/bin/codesign
[ -e /usr/bin/libtool ] || ln -s /usr/bin/llvm-libtool-darwin-18 /usr/bin/libtool
BLOOD_CC=$dir/aarch64/clang blood build --release --target macos-arm64 -o "$out/tez-macos-aarch64"
BLOOD_CC=$dir/aarch64/clang blood build tez --release --lto off --target macos-arm64 --emit staticlib -o "$dir/libtez.a"
"$ZIG" cc -target aarch64-macos.11.0 -dynamiclib -O2 -Wl,-u,_tez_open,-u,_tez_close,-u,_tez_run,-u,_tez_lines,-u,_tez_take "$dir/libtez.a" \
    -Wl,-dead_strip -Wl,-x -install_name @rpath/libtez.dylib -o "$out/libtez-macos-aarch64.dylib"
export BLOOD_CPU=x86-64-v2 BLOOD_CC=$dir/x86_64/clang
blood build --release --target macos-x64 -o "$out/tez-macos-x86_64"
# for an Intel library Blood calls /usr/bin/clang whatever BLOOD_CC says
was=$(readlink /usr/bin/clang); trap 'ln -sfn "$was" /usr/bin/clang' EXIT; ln -sfn "$dir/x86_64/clang" /usr/bin/clang
blood build tez --release --lto off --target macos-x64 --emit cdylib -o "$out/libtez-macos-x86_64.dylib"
