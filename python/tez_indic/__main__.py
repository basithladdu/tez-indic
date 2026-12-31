"""The `tez` command: runs the program that comes with the package."""
import os
import shutil
import subprocess
import sys
import sysconfig

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    program = os.path.join(HERE, 'tez.exe' if os.name == 'nt' else 'tez')
    args = sys.argv[1:]
    if not os.path.exists(program):
        # on Linux pip puts it beside Python
        program = os.path.join(sysconfig.get_path('scripts'), 'tez')
        if not os.access(program, os.X_OK) or open(program, 'rb').read(4) != b'\x7fELF':
            program = shutil.which('tez') or ''
    if not os.path.exists(program) or (os.name != 'nt' and open(program, 'rb').read(2) == b'#!'):
        from tez_indic.cli.cliparser import main as slow
        return slow()
    if args[:1] == ['morph'] and '--models' not in args:
        args += ['--models', os.path.join(HERE, 'data', 'morph')]
    if os.name == 'nt':
        sys.exit(subprocess.call([program] + args))
    os.execv(program, [program] + args)


if __name__ == '__main__':
    main()
