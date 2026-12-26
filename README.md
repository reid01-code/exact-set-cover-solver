# exact-set-cover-solver

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?ref=wtxbaxzn)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/reid01-code/exact-set-cover-solver/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?ref=wtxbaxzn)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/reid01-code/exact-set-cover-solver/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?ref=wtxbaxzn)

Exact minimum set cover in pure Python 3.13 (standard library only): reads batched cases from stdin and prints the optimal subset count per case, or -1 when full coverage is impossible. Bitmask branch-and-bound with greedy upper bounds, a packing lower bound, and dominated-subset removal.

Run:

```sh
python3 main.py
```
