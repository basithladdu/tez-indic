# Tez Indic guide

Install it, run one command, then look up the rest when you need it.

## 1. Install

You need Python 3.8 or newer. Pick your computer:

**Linux** (Intel or AMD)

```sh
pip install https://github.com/basithladdu/tez-indic/raw/packages/tez_indic-0.92.3-py3-none-manylinux_2_17_x86_64.whl
```

**Windows**

```sh
pip install https://github.com/basithladdu/tez-indic/raw/packages/tez_indic-0.92.3-py3-none-win_amd64.whl
```

**Mac with an Apple chip** (M1 or newer)

```sh
pip install https://github.com/basithladdu/tez-indic/raw/packages/tez_indic-0.92.3-py3-none-macosx_11_0_arm64.whl
```

**Mac with an Intel chip**

```sh
pip install https://github.com/basithladdu/tez-indic/raw/packages/tez_indic-0.92.3-py3-none-macosx_11_0_x86_64.whl
```

**Linux on ARM** (Raspberry Pi 64-bit, AWS Graviton)

```sh
pip install https://github.com/basithladdu/tez-indic/raw/packages/tez_indic-0.92.3-py3-none-manylinux_2_17_aarch64.whl
```

Check that it works:

```sh
tez --version
```

It should print `tez 0.92.3`. Nothing else gets installed, and you don't need indic-nlp-library.

**No Python?** Download the program alone from the [packages branch](https://github.com/basithladdu/tez-indic/tree/packages): `tez-linux-x64`, `tez-linux-arm64`, `tez-windows-x64.exe`, `tez-macos-arm64` or `tez-macos-x64`. On Linux and Mac, run `chmod +x` on it first. `SHA256SUMS` is there to check the download.

## 2. Your first file

Put some Hindi in a file called `in.txt`, then turn it into Telugu letters:

```sh
tez script_convert -l hi -t te in.txt out.txt
```

Every command works like this: the command, `-l` and the language, the file to read, the file to write. `out.txt` is replaced if it exists. Use `-` to print to the screen:

```sh
tez script_convert -l hi -t te in.txt -
```

## 3. All the commands

| Command | You give it | You get |
|---|---|---|
| `normalize -l hi` | text with letters typed in different ways | the same letters, written one way |
| `tokenize -l hi` | नमस्ते, दुनिया! | नमस्ते , दुनिया ! |
| `detokenize -l hi` | नमस्ते , दुनिया ! | नमस्ते, दुनिया! |
| `sentence_split -l hi` | डॉ. राव आज आए। वे कल जाएंगे। | डॉ. राव आज आए।<br>वे कल जाएंगे। |
| `syllabify -l hi` | विद्यालय | वि द्या ल य |
| `morph -l hi` | किताबें | किताब ें |
| `script_convert -l hi -t te` | नमस्ते | నమస్తే |
| `script_unify -l te -c hi` | నమస్తే | नमस्ते |
| `indic2roman -l hi` | नमस्ते | namaste |
| `roman2indic -l hi` | namaste | नमस्ते |
| `prep -l te` | నమస్తే, భారత్! | नमस्ते , भारत् ! |
| `wc` | any text | lines, words, letters |

Changing the script changes the letters, not the language. It doesn't translate.

`tez --help` lists the extra options.

## 4. Languages

| Code | Language | Code | Language | Code | Language |
|---|---|---|---|---|---|
| `hi` | Hindi | `bn` | Bengali | `ta` | Tamil |
| `mr` | Marathi | `as` | Assamese | `te` | Telugu |
| `ne` | Nepali | `pa` | Punjabi | `kn` | Kannada |
| `sa` | Sanskrit | `gu` | Gujarati | `ml` | Malayalam |
| `kK` | Konkani | `or` | Odia | `si` | Sinhala |
| `sd` | Sindhi | `ur` | Urdu | | |

- Urdu has `normalize`, `tokenize`, `detokenize`, `sentence_split` and `wc` only.
- `morph` has no word list for `as`, `ne`, `or`, `sd` and `si`.
- Sindhi means Sindhi written in Devanagari.

## 5. In Python

**You already use indic-nlp-library.** Keep it installed, and add this line above your other imports:

```python
import tez_indic; tez_indic.speed_up()
```

Your code stays the same. To go back, delete the line.

**You are starting fresh.** You don't need indic-nlp-library. The modules have the same names, under `tez_indic`:

```python
from tez_indic.tokenize import indic_tokenize
indic_tokenize.trivial_tokenize('नमस्ते, दुनिया!', 'hi')
# ['नमस्ते', ',', 'दुनिया', '!']
```

**You have a lot of texts.** Give the whole list at once. This is where you gain the most, because it uses every core:

```python
from tez_indic import many

many.normalize(texts, 'hi')
many.tokenize(texts, 'hi')
many.detokenize(texts, 'hi')
many.sentence_split(texts, 'hi')
many.syllabify(words, 'hi')
many.script_convert(texts, 'hi', 'te')
many.to_roman(texts, 'hi')
many.from_roman(texts, 'hi')
```

## 6. How fast it is

| Work | indic-nlp-library | Tez |
|---|---|---|
| Get 100 MB in 10 languages ready for AI: clean it, split it into words, put it in one script | 12.3 to 13.2 s | 0.7 s |
| Turn 101 MB of Hindi into Telugu letters | 8.2 to 10.1 s | 0.23 s |
| Start and clean one word | 401 ms | 1.5 ms |
| Install | 160 MB | 0.6 MB program, 2.9 MB Python package |

That is one core. Most jobs are 3 to 35 times faster. Splitting syllables is about 1,100 times faster, because indic-nlp-library opens a pandas table for every letter there.

**When it won't help much:** calling it on one short sentence at a time in Python. That gains 1.1 to 30 times. Give it a list instead.

Every job and every language is in [BENCHMARKS.md](https://github.com/basithladdu/tez-indic/blob/main/BENCHMARKS.md).

## 7. Check it yourself

Don't take our word for it. This takes about a minute:

```sh
git clone https://github.com/basithladdu/tez-indic
cd tez-indic
python3 tests/test_golden.py
```

It compares 300 saved answers of indic-nlp-library with the answers Tez gives on your computer.

To race the two on your own text, install both and run:

```sh
pip install indic-nlp-library
python3 tests/race.py your-file.txt hi
```

It times both on one core, and tells you if a single byte differs.

## 8. Where the answers differ

indic-nlp-library has a few bugs. Where a bug only changes the output, Tez copies it, so your results stay the same. It differs in four places:

- **`sentence_split`** follows indic-nlp-library's GitHub code. The version on PyPI (0.92) loses text after two short forms in a row. Add `--like-0.92` if you need its exact output.
- **`roman2indic`** in indic-nlp-library's command line converts the wrong way round. Tez converts from English letters.
- **`lcsr`** always stops with an error there. It works in Tez.
- **Urdu** keeps its lines. indic-nlp-library joins the whole file into one line.

## 9. What it can't do yet

- **Very old computers:** it needs a processor from about 2009 or later, Linux from 2012 or later, or macOS 11 or later.
- **Alpine Linux:** not yet. Use a normal Python image such as `python:3.12-slim`.
- **Translation, speech and spell check:** not included. indic-nlp-library doesn't have them either.
- **Urdu word splitting (`morph`):** not included, because the Urdu word list in indic-nlp-library is a copy of the Kannada one.

Tez is written in [Blood](https://github.com/anomalyco/blood), a new language that is still in early release.

## 10. When something goes wrong

| You see | Do this |
|---|---|
| `tez: command not found` | Run `python3 -m tez_indic` instead of `tez`. |
| `is not a supported wheel on this platform` | You picked the link for another computer, or yours is too old. See part 9. |
| `is not valid UTF-8` | Save the file as UTF-8 and try again. |
| `input and output are the same file` | Write to a new file name. |
| `no word model for ...` | `morph` doesn't have that language. See part 4. |
| Boxes or question marks on the screen | Your terminal has no font for that script. The file itself is fine. |

Something else? [Tell me on GitHub](https://github.com/basithladdu/tez-indic/issues/new). Add the command, the text and what you expected.

## 11. Questions

**Do I still need indic-nlp-library?**
No. Its rules and word lists are inside Tez. You only need it for `speed_up()`, which makes your copy of it fast.

**Is it the same output?**
Yes, except for the four places in part 8. We compared every command and option on real text and on random text made to break it. The tests are in the [tests folder](https://github.com/basithladdu/tez-indic/tree/main/tests).

**Isn't anything faster than Python?**
Mostly, yes. That's why we also raced the Rust tools that change scripts. The fastest we found, indic-transliteration, took 16 ms for 1 MB. Tez took 3.5 ms. They know more scripts than Tez does.

**Couldn't you just add a cache in Python?**
For syllables, yes: one line makes indic-nlp-library 26 times faster there. Tez is still 45 times faster than that. We found no one-line fix like that for the other jobs. The numbers are in the [benchmarks](https://github.com/basithladdu/tez-indic/blob/main/BENCHMARKS.md).

**Does my text leave my computer?**
No. Tez never goes online. On this website it runs inside your browser.

**Can I use it at work?**
Yes. It has the MIT licence. Keep the licence file with it.

**How do I remove it?**
`pip uninstall tez-indic`

## 12. Credit

The rules, tables and word lists come from [indic-nlp-library](https://github.com/anoopkunchukuttan/indic_nlp_library) by Anoop Kunchukuttan, with parts from Urdu Hack and Morfessor. The hard thinking is theirs. If Tez helps you, give their project a star too.
