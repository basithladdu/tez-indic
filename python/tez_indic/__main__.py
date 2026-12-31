"""The `tez` command: runs the program that comes with the package."""
import os
import shutil
import subprocess
import sys
import sysconfig

HERE = os.path.dirname(os.path.abspath(__file__))


def find():
    """The program, which pip puts beside Python."""
    name = 'tez.exe' if os.name == 'nt' else 'tez'
    folders = [HERE, sysconfig.get_path('scripts')]
    if f'{os.name}_user' in sysconfig.get_scheme_names():
        folders.append(sysconfig.get_path('scripts', f'{os.name}_user'))
    for path in [os.path.join(f, name) for f in folders] + [shutil.which('tez')]:
        if path and os.path.exists(path):
            with open(path, 'rb') as f:
                if f.read(2) != b'#!':  # a Python script would only lead back here
                    return path


def main():
    program, args = find(), sys.argv[1:]
    if not program:
        from tez_indic.cli.cliparser import main as slow
        return slow()
    if args[:1] == ['morph'] and '--models' not in args:
        args += ['--models', os.path.join(HERE, 'data', 'morph')]
    if os.name == 'nt':
        sys.exit(subprocess.call([program] + args))
    os.execv(program, [program] + args)


if __name__ == '__main__':
    main()
