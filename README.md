# tez-indic

The whole of [indic-nlp-library](https://github.com/anoopkunchukuttan/indic_nlp_library) (the usual
Python library for cleaning, splitting and converting Indian-language text) rebuilt in
[Blood](https://github.com/anomalyco/blood). It gives the same output, much faster.

Four ways to use it:

- **`tez`**, one program with all 11 commands. No Python needed.
- **`tez_indic`**, a Python package with the same functions, plus versions that take a whole list and use every core.
- **`tez_indic.speed_up()`**, one line that makes code already using `indicnlp` fast.
- **`files/`**, a page to use it on your own text and files, which stay on your device.

See it race: **[tez.wedevit.in](https://tez.wedevit.in)** (source in `web/`).

The launch film is written in Blood too, with Bloodshot (source in `film/`).

16 language codes (hi mr sa kK ne sd bn as pa gu or ta te kn ml si) and Urdu. The 11 word models are inside.

## Use

Files for Windows, Linux and ARM Linux are on the [packages branch](https://github.com/basithladdu/tez-indic/tree/packages).

```sh
pip install https://github.com/basithladdu/tez-indic/raw/packages/tez_indic-0.92.1-py3-none-manylinux_2_34_x86_64.whl
tez normalize -l hi in.txt out.txt
cat in.txt | tez tokenize -l ta - -
tez --help
```

```python
import tez_indic; tez_indic.speed_up()          # indicnlp, already installed, is now fast

from tez_indic import many
many.normalize(list_of_texts, 'hi')             # all cores
```

## How fast

One core, middle of 17 languages. The original is timed warm; ours includes start-up.

| job | original | tez | faster |
|---|---:|---:|---:|
| sentence_split: one sentence per line, 1.00 MB | 23 ms | 6.3 ms | **3.3×** |
| normalize: clean up the text, 1.00 MB | 22 ms | 3.3 ms | **6.6×** |
| detokenize: put punctuation back, 1.01 MB | 98 ms | 10.9 ms | **8.9×** |
| tokenize: split off punctuation, 1.00 MB | 50 ms | 4.8 ms | **10×** |
| morph: split words into parts, 0.20 MB | 169 ms | 9.0 ms | **16×** |
| script_unify: one script for all, 0.50 MB | 60 ms | 3.3 ms | **19×** |
| indic2roman: to English letters, 0.30 MB | 71 ms | 3.1 ms | **23×** |
| roman2indic: from English letters, 0.05 MB | 79 ms | 2.5 ms | **31×** |
| script_convert: change script, 1.00 MB | 133 ms | 4.0 ms | **34×** |
| syllabify: split words into syllables, 0.20 MB | 3,123 ms | 2.7 ms | **1,134×** |

So: 3 to 35 times faster at most jobs, and about 1,100 times at one, because the original opens a pandas table for every
letter there. Against the best Rust converter we found, changing script is about 5 times faster.

A 101 MB Hindi file takes 0.08 to 0.22 seconds on four cores. Start-up is 1.5 ms against 401 ms.
One short sentence in Python gains less (1.1 to 30 times; one word into syllables about 500), because the call itself costs time: use `many` for lists.

Every number, every language, how we tested and how to repeat it: [BENCHMARKS.md](BENCHMARKS.md).

## How small

`tez` is one 0.6 MB file. The original installs 160 MB: itself and 30 other Python packages.

## How we know it is the same

- `tests/test_all.py`: every command and option, against the original. 952 of 952 the same (918 of 918 again on the final build), on real Wikipedia text and on random text made to break it.
- `tests/test_api.py`: the Python functions. 239,625 of 239,625 the same as version 0.92, and the same count against the newer GitHub code.
- `tests/test_many.py`: 576,000 list results the same as one by one.
- `tests/test_sound.py`: every function on how letters sound, all letters of 16 languages, the same.
- `tests/test_golden.py`: 300 saved answers of the original. Needs only Python: `python3 tests/test_golden.py`.

## Where it differs, on purpose

The original has bugs. Where one only changes output, we copy it. We differ here:

- `sentence_split` follows the GitHub code. The version on PyPI (0.92) silently **drops text** after two abbreviations in a row and splits inside web addresses. `--like-0.92` gives the old result.
- `roman2indic` on the original's command line runs the opposite conversion. Ours converts the right way.
- `lcsr` always raises TypeError in the original. Ours works.
- Urdu files keep their lines. The original glues the file into one line, and needs Urdu Hack and TensorFlow; ours needs nothing.

Copied as they are: the ITRANS spelling `L^i` cannot be read back, the relaxed nasal option removes some commas, and the Urdu word model is a byte copy of the Kannada one, so don't rely on it.

## Limits

- Linux needs glibc 2.34 or newer. All builds need a processor from about 2009 or later (x86-64-v2), or 64-bit ARM.
- The Windows build was tested under Wine with real Windows Python, not on a Windows PC.
- No macOS build: linking one needs Apple's SDK.
- The functions on how letters sound are still Python and need numpy and pandas. A table of all letter pairs is
  about 250 times faster, one letter 9 times, comparing two letters 1.5 times.
- Blood is an early pre-release (built with 0.0.27) and may change under this code.

## Build

`./build.sh` for this computer, `tools/all-systems.sh` for Linux, ARM Linux and Windows,
`python3 tools/wheels.py` for the packages, `tools/web.sh` for the pages in `files/` and
`web/public/` (serve either folder with any web server; everything runs in the browser).

## Credit

The rules, tables and models come from [indic-nlp-library](https://github.com/anoopkunchukuttan/indic_nlp_library)
by Anoop Kunchukuttan, with parts of Urdu Hack and Morfessor. See `LICENSE`. The hard thinking is theirs; we made it fast.
Test sentences are from Wikipedia (CC BY-SA 4.0).
