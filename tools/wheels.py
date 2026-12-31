"""Makes one Python wheel for each system from what all-systems.sh built, in dist/.
Usage: python wheels.py"""
import base64, hashlib, os, stat, zipfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
package, dist = os.path.join(root, 'python', 'tez_indic'), os.path.join(root, 'dist')
VERSION = '0.92.3'
BUILT = {'_call.abi3.so', '_call.pyd', 'libtez.so', 'libtez.dylib', 'tez.dll', 'tez', 'tez.exe'}
SYSTEMS = {
    'manylinux_2_17_x86_64': {'libtez.so': 'libtez-linux-x64.so', 'tez': 'tez-linux-x64', '_call.abi3.so': 'call-linux-x64.so'},
    'manylinux_2_17_aarch64': {'libtez.so': 'libtez-linux-arm64.so', 'tez': 'tez-linux-arm64', '_call.abi3.so': 'call-linux-arm64.so'},
    'win_amd64': {'tez.dll': 'tez-windows-x64.dll', 'tez.exe': 'tez-windows-x64.exe', '_call.pyd': 'call-windows-x64.pyd'},
    'macosx_11_0_arm64': {'libtez.dylib': 'libtez-macos-aarch64.dylib', 'tez': 'tez-macos-aarch64', '_call.abi3.so': 'call-macos-aarch64.so'},
    'macosx_11_0_x86_64': {'libtez.dylib': 'libtez-macos-x86_64.dylib', 'tez': 'tez-macos-x86_64', '_call.abi3.so': 'call-macos-x86_64.so'},
}
read = lambda p: open(p, 'rb').read()
common = {}
for folder, dirs, names in os.walk(package):
    dirs[:] = sorted(d for d in dirs if d != '__pycache__')
    for n in sorted(names):
        path = os.path.join(folder, n)
        name = os.path.relpath(path, os.path.dirname(package)).replace(os.sep, '/')
        if n not in BUILT: common[name] = read(path)
for system, built in SYSTEMS.items():
    tag = f'py3-none-{system}'
    info = f'tez_indic-{VERSION}.dist-info'
    files = {**common, **{f'tez_indic/{k}': read(f'{dist}/{v}') for k, v in built.items()}}
    about = f'Metadata-Version: 2.1\nName: tez-indic\nVersion: {VERSION}\nSummary: The Indic NLP Library\'s functions, rebuilt in Blood: same answers, much faster\nLicense: MIT\nRequires-Python: >=3.8\nDescription-Content-Type: text/markdown\n\n'
    files[f'{info}/METADATA'] = about.encode() + read(f'{root}/python/README.md')
    files[f'{info}/WHEEL'] = f'Wheel-Version: 1.0\nGenerator: tez-indic\nRoot-Is-Purelib: false\nTag: {tag}\n'.encode()
    if 'linux' not in system:
        files[f'{info}/entry_points.txt'] = b'[console_scripts]\ntez = tez_indic.__main__:main\n'
    else:
        # the program itself, so that running it doesn't start Python first; `python -m tez_indic` finds it there too
        files[f'tez_indic-{VERSION}.data/scripts/tez'] = files.pop('tez_indic/tez')
    files[f'{info}/LICENSE'] = read(f'{root}/LICENSE')
    digest = lambda b: base64.urlsafe_b64encode(hashlib.sha256(b).digest()).rstrip(b'=').decode()
    files[f'{info}/RECORD'] = (''.join(f'{n},sha256={digest(b)},{len(b)}\n' for n, b in files.items()) + f'{info}/RECORD,,\n').encode()
    out = f'{dist}/tez_indic-{VERSION}-{tag}.whl'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            i = zipfile.ZipInfo(n, (2026, 12, 30, 0, 0, 0))
            i.external_attr = (stat.S_IFREG | (0o755 if n.endswith(('/tez', '.so')) else 0o644)) << 16
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, b)
    print(out, os.path.getsize(out))
