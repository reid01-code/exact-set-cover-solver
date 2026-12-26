# exact-set-cover-solver

Exact minimum set cover in pure Python 3.13 (standard library only): reads batched cases from stdin and prints the optimal subset count per case, or -1 when full coverage is impossible. Bitmask branch-and-bound with greedy upper bounds, a packing lower bound, and dominated-subset removal.

Run:

```sh
python3 main.py
```
