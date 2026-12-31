# Changing Tez

The one rule: the output stays byte for byte what indic-nlp-library writes, except in the four places the [README](README.md#where-it-differs-on-purpose) names.

1. Install [Blood](https://github.com/anomalyco/blood) 0.0.27 and `clang-18`.
2. Change the code in `blood/`. Each command has its own file, and `main.blood` reads the command line.
3. `./build.sh`
4. `python3 tests/test_golden.py` compares 300 saved answers and needs nothing else.
5. If you touched a command, run `python3 tests/test_all.py fuzz NAME` too. The top of that file says what it needs.
6. For speed, `tests/bench.py` measures every command. Run it before and after.

Reporting a mistake is just as useful. Send the command, the text, what you got and what indic-nlp-library gives.
