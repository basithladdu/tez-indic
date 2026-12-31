# What changed

## 0.92.2, 31 December 2026

- **Fixed: `tez ... - >> file` and `tez ... >> file` erased what was already in the file.** If you used 0.92.1 like that, update.
- `tez` from pip starts in about 1 ms on Linux. Before, it started Python first, which took 25 ms.
- `tez COMMAND --help`, `tez help` and `tez --version` work. Errors name the language or option that is wrong.
- The functions on how letters sound no longer need numpy or pandas.
- `speed_up()` says what to do when indic-nlp-library isn't installed.
- New: [a guide](docs/GUIDE.md), and `tests/race.py` to race both on your own text.

## 0.92.1, 30 December 2026

First public version: all 11 commands and the Python functions of indic-nlp-library 0.92, in Blood.
