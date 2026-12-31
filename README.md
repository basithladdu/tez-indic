<div align="center">

<a href="https://tez.wedevit.in"><img src="web/public/share.jpg" width="760" alt="तेज़, the Hindi word for fast, in red liquid letters"></a>

# Tez Indic

**[indic-nlp-library](https://github.com/anoopkunchukuttan/indic_nlp_library), the Python toolkit for Indian languages, rebuilt in [Blood](https://github.com/anomalyco/blood). Same output, much faster.**

[See it race](https://tez.wedevit.in) · [Guide](https://tez.wedevit.in/guide) · [Benchmarks](BENCHMARKS.md) · [What changed](CHANGELOG.md)

</div>

> The rules, tables and word lists are the work of [Anoop Kunchukuttan](https://github.com/anoopkunchukuttan/indic_nlp_library). If Tez helps you, give that project a star too.

## Install

On Linux, with Python 3.8 or newer:

```sh
pip install https://github.com/basithladdu/tez-indic/raw/packages/tez_indic-0.92.3-py3-none-manylinux_2_17_x86_64.whl
```

For Mac, Windows, Linux on ARM, or without Python, see [the guide](docs/GUIDE.md#1-install). Nothing else gets installed, and you don't need indic-nlp-library.

## Use

**On files:**

```sh
tez script_convert -l hi -t te in.txt out.txt   # Hindi into Telugu letters
tez normalize -l hi in.txt out.txt              # clean up the text
tez --help                                      # all 12 commands
```

**In code that already uses indic-nlp-library**, add one line above the other imports:

```python
import tez_indic; tez_indic.speed_up()
```

**In new code**, give it a whole list and it uses every core:

```python
from tez_indic import many
many.normalize(list_of_texts, 'hi')
```

It knows 17 languages: Hindi, Marathi, Nepali, Sanskrit, Konkani, Sindhi, Bengali, Assamese, Punjabi, Gujarati, Odia, Tamil, Telugu, Kannada, Malayalam, Sinhala and Urdu. [The guide](docs/GUIDE.md) has an example of every command.

## How fast

One core, middle of 17 languages. indic-nlp-library is timed warm, without its loading. Tez includes its start-up.

| job | indic-nlp-library | Tez | faster |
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

So: 3 to 35 times faster at most jobs, and about 1,100 times at one, because indic-nlp-library opens a pandas table for every
letter there. Against the best Rust converter we found, changing script is about 5 times faster.

**Text ready for AI:** 100 MB of Wikipedia in 10 languages, cleaned, split into words and put in one script: about 13 seconds against 0.7, on one core. AI4Bharat's translator [does these three steps](https://github.com/AI4Bharat/IndicTrans2/blob/main/inference/engine.py) before it translates.

A 101 MB Hindi file into Telugu letters: 8.2 to 10.1 seconds against 0.23, on one core. Start-up is 1.5 ms against 401 ms.
One short sentence in Python gains less (1.1 to 30 times; one word into syllables about 500), because the call itself costs time: use `many` for lists.

Every number, every language, how we tested and how to repeat it: [BENCHMARKS.md](BENCHMARKS.md).

## How small

The program is one 0.6 MB file. The Python package is 2.9 MB with its 11 word lists. Installing indic-nlp-library brings 160 MB: itself and 30 other packages.

## Check it yourself

```sh
git clone https://github.com/basithladdu/tez-indic && cd tez-indic
python3 tests/test_golden.py                # 300 saved answers of indic-nlp-library against your Tez
python3 tests/race.py your-file.txt hi      # both on your own text; needs pip install indic-nlp-library
```

What we ran, against version 0.92 and the newer GitHub code:

- `tests/test_all.py`: every command and option on Wikipedia text, and on random text made to break it. 952 of 952 the same. On text we had never used before (treebanks and fresh articles, all 17 languages), 476 of 476 the same.
- `tests/test_api.py`: the Python functions. 256,121 of 256,121 the same.
- `tests/test_many.py`: 576,000 list results the same as one by one.
- [On GitHub's own machines](https://github.com/basithladdu/tez-indic/actions): the published package on real Linux, ARM Linux, Windows, Apple-chip Mac and Intel Mac.
- `tests/test_sound.py`: every function on how letters sound, all letters of 16 languages, the same.

## Where it differs, on purpose

indic-nlp-library has a few bugs. Where one only changes the output, Tez copies it. It differs here:

- `sentence_split` follows the library's GitHub code. The version on PyPI (0.92) silently **drops text** after two abbreviations in a row and splits inside web addresses. `--like-0.92` gives the old result.
- `roman2indic` on the library's command line runs the opposite conversion. Tez converts from English letters.
- `lcsr` always raises TypeError there. It works in Tez.
- Urdu files keep their lines. The library glues the file into one line, and needs Urdu Hack and TensorFlow. Tez needs nothing.

Copied as they are: the ITRANS spelling `L^i` cannot be read back, and the relaxed nasal option removes some commas.

## Limits

- It needs a processor from about 2009 or later (x86-64-v2), or 64-bit ARM. Linux from 2012 on (glibc 2.17), macOS 11 or newer. Alpine Linux doesn't work yet.
- One short sentence at a time in Python gains 1.1 to 30 times, because the call itself costs time. Use `many` for lists.
- The functions on how letters sound are plain Python. They need no other package, and return numpy arrays if you have numpy, lists if you don't. A table of all letter pairs is 60 to 100 times faster. Comparing two letters is about the same as before.
- Blood is an early pre-release (built with 0.0.27) and may change under this code.

## Build

`./build.sh` for this computer, `tools/all-systems.sh` for Linux, ARM Linux and Windows, `tools/mac.sh` for Macs,
`python3 tools/wheels.py` for the packages, `tools/web.sh` for what the pages in `files/` and
`web/public/` load, `python3 tools/guide.py` for the guide page. The launch film is made with
Bloodshot, also in Blood (source in `film/`).

## Help and mistakes

Something wrong, missing or slower than we say? [Open an issue](https://github.com/basithladdu/tez-indic/issues/new). Want to change something yourself? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credit

The rules, tables and word lists come from [indic-nlp-library](https://github.com/anoopkunchukuttan/indic_nlp_library)
by Anoop Kunchukuttan, with parts of Urdu Hack and Morfessor. See `LICENSE`. The hard thinking is theirs; we made it fast.
Test sentences are from Wikipedia (CC BY-SA 4.0).
