// The original library, unchanged, on Python in the browser (Pyodide).
importScripts('https://cdn.jsdelivr.net/pyodide/v0.29.0/full/pyodide.js');
const say = text => postMessage({ say: text });
const ready = (async () => {
  say('Loading Python');
  const py = await loadPyodide();
  say('Loading numpy and pandas, which the original needs');
  await py.loadPackage(['numpy', 'pandas']);
  say('Starting the original library');
  for (const { path, text } of await (await fetch(new URL('original.json', location.href))).json()) {
    py.FS.mkdirTree('/o/' + path.slice(0, path.lastIndexOf('/')));
    py.FS.writeFile('/o/' + path, text);
  }
  py.runPython(`
import sys, time; sys.path.insert(0, '/o')
from indicnlp import common, loader; common.set_resources_path('/o/res'); loader.load()
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory
from indicnlp.tokenize.indic_tokenize import trivial_tokenize
from indicnlp.transliterate.unicode_transliterate import UnicodeIndicTransliterator as U, ItransTransliterator as I
from indicnlp.syllable.syllabifier import orthographic_syllabify
N = IndicNormalizerFactory().get_normalizer('hi')
F = {'normalize': N.normalize, 'tokenize': lambda s: ' '.join(trivial_tokenize(s, 'hi')),
     'script_convert': lambda s: U.transliterate(s, 'hi', 'ta'), 'indic2roman': lambda s: I.to_itrans(s, 'hi'),
     'syllabify': lambda s: ' '.join(' '.join(orthographic_syllabify(w, 'hi')) for w in s.strip().split(' '))}
def race(what, text, seconds, tell):
    f = F[what]; out = []; n = 0; t0 = last = time.perf_counter()
    for line in text.split('\\n')[:-1]:
        out.append(f(line)); n += len(line.encode()) + 1; t = time.perf_counter()
        if t - last > .1: last = t; tell(n)
        if t - t0 > seconds: break
    return '\\n'.join(out) + '\\n', n, (time.perf_counter() - t0) * 1000
`);
  return py;
})();
onmessage = async ({ data: { id, what, text } }) => {
  try {
    const py = await ready;
    say('');
    const r = py.globals.get('race')(what, text, 4, n => postMessage({ id, at: n })).toJs();
    postMessage({ id, out: r[0], n: r[1], ms: r[2] });
  } catch (e) { postMessage({ id, error: e.message }); }
};
