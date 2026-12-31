# Speed tests

30 December 2026. Same text, same machine, same answers.

## The result

Ordinary files, about 1 MB or less, one core, middle of 17 languages:

| job | text | indic-nlp-library | Tez | faster | range over languages |
|---|---:|---:|---:|---:|---|
| sentence_split: one sentence per line | 1.00 MB | 23 ms | 6.3 ms | **3.3×** | 1.8 (sd) to 7.8 (ur) |
| normalize: clean up the text | 1.00 MB | 22 ms | 3.3 ms | **6.6×** | 3.6 (si) to 19 (ur) |
| detokenize: put punctuation back | 1.01 MB | 98 ms | 10.9 ms | **8.9×** | 8.2 (ta) to 13 (ur) |
| tokenize: split off punctuation | 1.00 MB | 50 ms | 4.8 ms | **10×** | 4.3 (ur) to 13 (pa) |
| morph: split words into parts | 0.20 MB | 169 ms | 9.0 ms | **16×** | 10 (hi) to 37 (sa) |
| script_unify: one script for all | 0.50 MB | 60 ms | 3.3 ms | **19×** | 14 (pa) to 22 (si) |
| indic2roman: to English letters | 0.30 MB | 71 ms | 3.1 ms | **23×** | 20 (ta) to 32 (sd) |
| roman2indic: from English letters | 0.05 MB | 79 ms | 2.5 ms | **31×** | 28 (ta) to 38 (sd) |
| script_convert: change script | 1.00 MB | 133 ms | 4.0 ms | **34×** | 24 (ta) to 42 (si) |
| syllabify: split words into syllables | 0.20 MB | 3,123 ms | 2.7 ms | **1,134×** | 922 (mr) to 1,463 (te) |

All 159 outputs were the same as indic-nlp-library's, byte for byte, in all 8 runs of each.
Most jobs are 3 to 35 times faster. Syllables are about 1,100 times faster, and that is not a normal case: indic-nlp-library
opens a pandas table for every single letter. Don't quote that number for the whole library.

**Couldn't you just cache that in Python?** Yes, and you should if you stay with indic-nlp-library. We put
`functools.lru_cache` on its letter table and split the same 60,000 Hindi words, one core: 177 µs a word as it is, 6.7 µs with
the cache (26 times faster), 2.0 µs if you also cache whole words. Tez took 0.15 µs a word, with starting up and writing the
file: 45 times faster than the cached letters, 14 times faster than the cached words.

## Against other fast converters

indic-nlp-library is slow Python, so beating it is not enough. These are the best other script converters we found, turning
1 MB of Hindi into Telugu letters, one core, 7 runs:

| program | time | words the same as ours |
|---|---:|---:|
| **tez** | **3.5 ms** | |
| indic-transliteration 2.7.6 (Rust core) | 16 ms | 97.5% |
| vidyut-lipi 0.4.0 (Rust) | 26 ms | 99.4% |
| shlesha 0.5.7 (Rust) | 31 ms | 99.5% |
| aksharamukha 2.3 (Python) | 1,990 ms | 88.7% |

They do more scripts than we do, and follow finer rules for some letters (Aksharamukha most of all). If you need
Grantha or IAST, use them. Each got the text both whole and line by line, and its better time is the one shown.

## Text ready for an AI model

The most common reason to use indic-nlp-library: clean the text, split it into words, put every language in one script.
AI4Bharat's IndicTrans2 [does these three steps](https://github.com/AI4Bharat/IndicTrans2/blob/main/inference/engine.py) before it translates. 100 MB of Wikipedia, 10 MB each of Hindi,
Bengali, Marathi, Telugu, Tamil, Gujarati, Kannada, Malayalam, Odia and Punjabi, one core:

| | time |
|---|---:|
| indic-nlp-library, loading, reading and writing not counted | 12.3 to 13.2 s |
| Tez, three whole programs, from file to file | 0.71 to 0.75 s |

About 17 times faster, and the same bytes in all 10 languages. With 4 cores Tez took 0.41 s. This is only the text work: the AI
model itself takes far longer and doesn't get faster. (`tests/ready_for_ai.py`)

## A big file

101 MB of Hindi, 5 runs, whole program:

| job | 1 core | 4 cores | most memory |
|---|---:|---:|---:|
| normalize | 0.15 s | 0.08 s | 71 MB |
| tokenize | 0.37 s | 0.13 s | 72 MB |
| syllabify | 0.67 s | 0.22 s | 78 MB |
| script_convert | 0.24 s | 0.10 s | 71 MB |

indic-nlp-library on the same file, Hindi to Telugu letters (`script_convert`), one core, loading not counted: 9.3, 9.4 and 10.1 s. Tez in the same session, whole program: 0.23 s. The two answers were the same, byte for byte. (`tests/bench_big_original.py`)

At its measured speed indic-nlp-library would need about 26 minutes for the syllables. We did not sit through that.

## Small

| | indic-nlp-library | Tez |
|---|---:|---:|
| what you install | 160 MB, 31 Python packages | 0.6 MB, one file |
| start and clean one word | 401 ms | 1.5 ms |
| memory for one word | 105 MB | 14 MB |

Splitting words into parts also needs word models: 7 MB with ours, a 209 MB download (which holds other data too) with indic-nlp-library.

## Every language

Times faster, same runs as the first table. Empty: indic-nlp-library can't do it.

| | sentence_split | normalize | detokenize | tokenize | morph | script_unify | indic2roman | roman2indic | script_convert | syllabify |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| as | 2.1 | 6.1 | 8.9 | 11 |  | 17 | 24 | 31 | 36 | 1,012 |
| bn | 2.4 | 5.2 | 8.9 | 9.8 | 12 | 16 | 24 | 32 | 33 | 1,402 |
| gu | 3.3 | 5.8 | 8.6 | 12 | 12 | 19 | 20 | 31 | 30 | 1,059 |
| hi | 2.2 | 7.3 | 9.3 | 10 | 10 | 20 | 22 | 31 | 32 | 1,228 |
| kK | 3.7 | 6.4 | 8.9 | 9.2 | 20 | 18 | 27 | 35 | 32 | 1,140 |
| kn | 4.9 | 5.9 | 8.7 | 10 | 13 | 19 | 20 | 30 | 34 | 1,243 |
| ml | 5.9 | 6.3 | 8.7 | 9.7 | 30 | 18 | 25 | 29 | 34 | 1,136 |
| mr | 3.7 | 8.1 | 9.4 | 12 | 16 | 20 | 23 | 31 | 33 | 922 |
| ne | 1.8 | 7.7 | 9.0 | 10 |  | 19 | 23 | 32 | 34 | 1,076 |
| or | 2.6 | 7.7 | 9.0 | 11 |  | 19 | 26 | 31 | 34 | 1,222 |
| pa | 2.5 | 6.6 | 9.8 | 13 | 10 | 14 | 20 | 33 | 32 | 1,132 |
| sa | 2.0 | 7.9 | 8.7 | 10 | 37 | 18 | 22 | 29 | 33 | 1,143 |
| sd | 1.8 | 7.2 | 8.8 | 10 |  | 20 | 32 | 38 | 40 | 947 |
| si | 4.0 | 3.6 | 9.5 | 11 |  | 22 | 23 | 31 | 42 | 986 |
| ta | 4.4 | 6.0 | 8.2 | 9.9 | 17 | 17 | 20 | 28 | 24 | 1,104 |
| te | 5.3 | 7.5 | 9.4 | 13 | 19 | 18 | 21 | 31 | 35 | 1,463 |
| ur | 7.8 | 19 | 13 | 4.3 |  |  |  |  |  |  |

## How we tested

We read how others do it first: "Fair Benchmarking Considered Difficult" (Raasveldt and others, DBTest 2018), hyperfine,
and the tests of tokbench and gigatoken. From them:

1. **Same machine, same text, one core each.** Intel Xeon at 2.1 GHz, 4 cores, 16 GB, Linux. Python 3.13, indic-nlp-library 0.92, Blood 0.0.27.
2. **indic-nlp-library gets the better deal.** It is timed warm, inside one running program: loading Python, its tables and models is not
   counted. Ours is timed as a whole program, start-up, reading and writing included.
3. **New text every run.** indic-nlp-library remembers words it has split before, so repeating a text would flatter it, and us.
4. **They take turns**, so a slow moment of the machine hits both. 7 runs after one warm-up; the middle one counts. All runs are in `tests/bench_results.json`.
5. **Answers first.** Every output is compared. A wrong answer would not count as a time.
6. **Files in memory, not on disk.** Our first try used the disk, and its pauses made some runs 100 times slower than others. We threw that run away.
7. **Real text**: Wikipedia articles in each language. Sindhi, in Devanagari, had to use the Hindi text.

What we changed for fairness: `sentence_split` runs with `--like-0.92`, the same rules as the version it is compared with.
In Urdu indic-nlp-library glues all lines into one; it is given the lines one by one here.

What is missing: a run by someone else, on another kind of computer. Speeds will differ there. We expect a similar gap but have not checked.

## Run it yourself

```sh
python3 tests/test_golden.py                                  # same answers? needs only Python
python3 tests/bench.py out.json 1 hi te ta                    # core 1, three languages
python3 tests/bench_rivals.py                                 # the other converters
python3 tests/bench_big.py
```

`tests/test_all.py` says which folders to set first (`CORPUS`, `INDIC_RESOURCES_PATH`, `URDUHACK`).
