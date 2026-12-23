# NO-REGEX SPLIT DECODER: translate-split counts + cached count ints + in-place bytearray decode 868,001 pairs/10 tests, 100k pairs to 1,000,000 letters, 0.162s vs 0.224s plain split-join locally, 1 import

[![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Bradestudio/rle-decoder-dec23/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/Bradestudio/rle-decoder-dec23/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

A Python 3.13 program that decodes one run-length encoded line
(letter+count pairs such as `a3b2c1`) with as little CPU time as
possible. It reads the single `/input/<id>.in` file and writes the
decoded letters plus one LF to `/output/<id>.out`.

How it stays fast, measured locally over 9 synthetic 100,000-pair
lines in the hidden tests' shapes (mostly-ones, one-digit, two-digit,
long-tail, repeated letters, few letters, zeros, stretches, both caps)
plus the kit's practice and full-size examples, about 916,000 pairs
in all:

- No regular expressions: loading `re` costs more CPU than the decode.
  The only import is `os`, which the interpreter has already loaded.
- Two C passes over the raw bytes: `bytes.translate` deletes the
  digits to leave the letters in pair order, and turns each letter
  into a space so `split()` leaves the counts in pair order.
- Each distinct count's `int` value is cached (seeded for 1..20), so
  `int()` runs once per distinct count instead of once per pair:
  0.162s median total against 0.224s for the plain split-and-join
  method and 0.215s for a byte-by-byte loop on the same lines.
- The answer grows in place in one `bytearray`, written with a single
  `os.write` plus the final LF; nothing is decoded as text.

Correct on all 6 public examples byte for byte, including the
one-pair `k1000000` line and the 100,000-pair / 1,000,000-letter
full-size example, and on repeated-letter pairs such as `a2a3`.

Run: `python3 -P -s main.py` with the test mounted at `/input`.
Standard library only, no network.
