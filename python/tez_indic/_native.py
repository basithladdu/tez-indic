"""Calls into the Blood library next to this file."""
import ctypes
import functools
import os
import re
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_NAME = {'win32': 'tez.dll', 'darwin': 'libtez.dylib'}.get(sys.platform, 'libtez.so')
_BUSY = 2**64 - 2
_BAD = 2**64 - 3


def _load():
    path = os.path.join(HERE, _NAME)
    if os.environ.get('TEZ_INDIC_PURE') or not os.path.exists(path):
        return None, None
    try:
        # short calls keep Python's lock, which is cheaper than handing it over; long ones let go
        held, free = ctypes.PyDLL(path), ctypes.CDLL(path)
    except OSError:
        return None, None
    p, n, h = ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint64
    for lib in (held, free):
        lib.tez_open.argtypes, lib.tez_open.restype = [p, n, p, n, ctypes.c_void_p, n], h
        lib.tez_run.argtypes, lib.tez_run.restype = [h, p, n, ctypes.c_void_p, n], h
        lib.tez_lines.argtypes, lib.tez_lines.restype = [h, p, n, ctypes.POINTER(h)], h
        lib.tez_take.argtypes, lib.tez_take.restype = [h, ctypes.c_void_p, n], h
    return held, free


held, free = _load()
try:
    from tez_indic import _call
    if held is None or not _call.bind(ctypes.cast(held.tez_run, ctypes.c_void_p).value):
        _call = None
except ImportError:
    _call = None
_room = threading.local()
_PLAIN = [chr(c) for c in range(1, 0x1B) if not 9 <= c <= 13]
_BLANK = [chr(c) for c in range(0x1C, 0x20)]


def _stand_in(text, choices):
    """A character that isn't in `text` and that the commands treat as they would a line end."""
    for c in choices:
        if c not in text:
            return c
    return None


class Command:
    """One command of `tez` with its options, ready to run."""

    def __init__(self, args, model=b''):
        why = ctypes.create_string_buffer(300)
        line = '\n'.join(args).encode()
        self.handle = held.tez_open(line, len(line), model, len(model), why, len(why))
        if not self.handle:
            raise ValueError(why.value.decode() or 'could not prepare ' + ' '.join(args))
        # these know what to do with a line end inside a text
        self.keeps_lines = args[0] == 'normalize'
        self.needs_lines = self.keeps_lines and ('ur' in args or '--addak' in args)
        self.splits = args[0] == 'sentence_split'

    def _run(self, text):
        if _call is not None:
            return _call.run(self.handle, text)
        data = text.encode()
        try:
            buf, size = _room.buf
        except AttributeError:
            size = 1 << 16
            _room.buf = buf, size = ctypes.create_string_buffer(size), size
        n = len(data)
        lib = held if n < 1 << 16 else free
        while True:
            k = lib.tez_run(self.handle, data, n, buf, size)
            if k <= size:
                return str(memoryview(buf)[:k], 'utf-8')
            if k == _BUSY:
                time.sleep(0)
            elif k >= _BAD:
                raise RuntimeError('tez_run failed')
            elif k > 1 << 24:
                # too big to keep for the next call
                size = k
                buf = ctypes.create_string_buffer(size)
            else:
                size = k * 2
                _room.buf = buf, size = ctypes.create_string_buffer(size), size

    def run(self, text):
        """The answer for one text. None if this one has to take the slow way."""
        out, c = self._answer(text)
        return out.replace(c, '\n') if c else out

    def pieces(self, text):
        """The answer as a list of its lines, whose own line ends are still in them."""
        out, c = self._answer(text)
        if out is None:
            return None
        found = out.split('\n')[:-1]
        return [t.replace(c, '\n') for t in found] if c else found

    def _answer(self, text):
        """The answer and what stands in it for a line end, if anything does."""
        try:
            if '\n' not in text or self.keeps_lines:
                return self._run(text), None
            c = _stand_in(text, _BLANK if self.splits else _PLAIN)
            if c is None:
                return None, None
            return self._run(text.replace('\n', c)), c
        except UnicodeEncodeError:
            return self._answer_halves(text)

    def _answer_halves(self, text):
        """The answer for a text with halves of surrogate pairs, which can't be written as UTF-8.
        Private characters stand in for them: no command knows either."""
        if re.search('[\U000f0000-\U000f07ff]', text):
            return None, None
        out, c = self._answer(re.sub('[\ud800-\udfff]', lambda m: chr(ord(m[0]) + 0xE2800), text))
        return out and re.sub('[\U000f0000-\U000f07ff]', lambda m: chr(ord(m[0]) - 0xE2800), out), c

    def lines(self, texts):
        """The answers for many texts, on every core. None if they have to go one by one."""
        joined = '\n'.join(texts)
        n = len(texts)
        c = None
        if joined.count('\n') != n - 1:
            c = _stand_in(joined, _BLANK if self.splits else _PLAIN)
            if c is None or self.needs_lines:
                return None
            joined = '\n'.join([t.replace('\n', c) for t in texts])
        try:
            data = (joined + '\n').encode()
        except UnicodeEncodeError:
            return None
        size = ctypes.c_uint64()
        while True:
            h = free.tez_lines(self.handle, data, len(data), ctypes.byref(size))
            if h:
                break
            if size.value != _BUSY:
                raise RuntimeError('tez_lines failed')
            time.sleep(0.0001)
        buf = ctypes.create_string_buffer(size.value or 1)
        free.tez_take(h, buf, size.value)
        out = str(memoryview(buf)[:size.value], 'utf-8')
        if self.splits:
            found = _paragraphs(out)
            return [[t.replace(c, '\n') for t in f] for f in found] if c else found
        if c:
            return [t.replace(c, '\n') for t in out.split('\n')[:-1]]
        return out.split('\n')[:-1]


def _paragraphs(out):
    """One list of sentences for each empty line."""
    found, now = [], []
    for line in out.split('\n')[:-1]:
        if line:
            now.append(line)
        else:
            found.append(now)
            now = []
    return found


@functools.lru_cache(maxsize=None)
def command(*args):
    """The command for these arguments, opened once."""
    model = b''
    if args[0] == 'morph':
        with open(os.path.join(HERE, 'data', 'morph', args[args.index('-l') + 1] + '.tezm'), 'rb') as f:
            model = f.read()
    return Command(args, model)
