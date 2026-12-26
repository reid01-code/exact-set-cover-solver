#!/usr/bin/env python3
"""Exact minimum set cover solver.

Input (stdin):
  Line 1: T, the number of cases (1..64).
  Each case: "U M" (U in 1..40, M in 1..64), followed by M lines,
  each "k e1 e2 ... ek" with element indices in [0, U-1].
Output: one integer per case, the minimum number of subsets whose
union is {0..U-1}, or -1 when that is impossible.

Method: bitmask branch-and-bound. A greedy cover (plus deterministic
randomized greedy restarts on larger cases) gives an upper bound;
branching picks the uncovered element with the fewest covering subsets
and tries each of them; pruning uses a ceil bound and a packing bound
(a set of uncovered elements no two of which share a subset, so each
needs its own subset). Dominated subsets are removed up front and
dominated branch choices are skipped. The result is always exact.
"""

import random
import sys

sys.setrecursionlimit(10000)


def greedy_cover(masks, full):
    """Plain greedy: repeatedly take the subset covering the most new elements."""
    uncovered = full
    count = 0
    while uncovered:
        best_gain = 0
        best_mask = 0
        for m in masks:
            gain = (m & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best_mask = m
        if best_gain == 0:
            return 10 ** 9
        uncovered &= ~best_mask
        count += 1
    return count


def randomized_greedy_cover(masks, full, rng):
    """Greedy variant that picks randomly among the top few gains."""
    uncovered = full
    count = 0
    while uncovered:
        scored = []
        for m in masks:
            gain = (m & uncovered).bit_count()
            if gain:
                scored.append((gain, m))
        if not scored:
            return 10 ** 9
        scored = sorted(scored, key=lambda item: item[0], reverse=True)
        top = scored[:3]
        weights = [gain * gain for gain, _ in top]
        pick = rng.choices(top, weights=weights, k=1)[0][1]
        uncovered &= ~pick
        count += 1
    return count


def solve_one(universe_size, raw_masks):
    if universe_size == 0:
        return 0
    full = (1 << universe_size) - 1

    union = 0
    for m in raw_masks:
        union |= m
    if union != full:
        return -1

    # Drop empty and duplicate subsets, then any subset that is contained
    # in another one (swapping it for the larger one never hurts).
    masks = list({m for m in raw_masks if m})
    masks = [
        m
        for i, m in enumerate(masks)
        if not any(i != j and (m | other) == other for j, other in enumerate(masks))
    ]
    if full in masks:
        return 1

    coverers = [[] for _ in range(universe_size)]
    elem_union = [0] * universe_size
    for idx, m in enumerate(masks):
        rest = m
        while rest:
            lsb = rest & -rest
            elem = lsb.bit_length() - 1
            coverers[elem].append(idx)
            elem_union[elem] |= m
            rest ^= lsb

    best = [greedy_cover(masks, full)]
    if universe_size >= 25 and len(masks) >= 30:
        rng = random.Random(12345 + universe_size * 100 + len(masks))
        for _ in range(80):
            candidate = randomized_greedy_cover(masks, full, rng)
            if candidate < best[0]:
                best[0] = candidate

    def lower_bound(uncovered):
        max_gain = 0
        for m in masks:
            gain = (m & uncovered).bit_count()
            if gain > max_gain:
                max_gain = gain
        bound = (uncovered.bit_count() + max_gain - 1) // max_gain

        # Packing bound: greedily collect uncovered elements that pairwise
        # share no subset; each such element forces a distinct subset.
        remaining = uncovered
        packing = 0
        while remaining:
            chosen = -1
            chosen_cost = None
            rest = remaining
            while rest:
                lsb = rest & -rest
                elem = lsb.bit_length() - 1
                cost = (elem_union[elem] & remaining).bit_count()
                if chosen_cost is None or cost < chosen_cost:
                    chosen = elem
                    chosen_cost = cost
                    if cost == 1:
                        break
                rest ^= lsb
            packing += 1
            remaining &= ~elem_union[chosen]
        return max(bound, packing)

    if lower_bound(full) >= best[0]:
        return best[0]

    # Memo: reaching the same uncovered set at a depth no better than a
    # previous visit can never lead to a better total, so prune it.
    seen = {}

    def dfs(uncovered, depth):
        if uncovered == 0:
            if depth < best[0]:
                best[0] = depth
            return
        if depth + 1 >= best[0]:
            return
        if depth + lower_bound(uncovered) >= best[0]:
            return
        if seen.get(uncovered, 10 ** 9) <= depth:
            return
        seen[uncovered] = depth

        # Branch on the uncovered element with the fewest covering subsets.
        chosen_coverers = None
        rest = uncovered
        while rest:
            lsb = rest & -rest
            elem = lsb.bit_length() - 1
            cov = coverers[elem]
            if chosen_coverers is None or len(cov) < len(chosen_coverers):
                chosen_coverers = cov
                if len(cov) <= 1:
                    break
            rest ^= lsb

        # Only maximal new-coverage choices are worth trying.
        candidates = list({masks[idx] & uncovered for idx in chosen_coverers})
        candidates = [
            c
            for c in candidates
            if not any(c != other and (c | other) == other for other in candidates)
        ]
        candidates = sorted(candidates, key=lambda c: c.bit_count(), reverse=True)
        for new_cover in candidates:
            dfs(uncovered & ~new_cover, depth + 1)

    dfs(full, 0)
    return best[0]


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    pos = 0
    cases = data[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        universe_size = data[pos]
        subset_count = data[pos + 1]
        pos += 2
        masks = []
        for _ in range(subset_count):
            size = data[pos]
            pos += 1
            mask = 0
            for _ in range(size):
                mask |= 1 << data[pos]
                pos += 1
            masks.append(mask)
        answers.append(str(solve_one(universe_size, masks)))
    sys.stdout.write("\n".join(answers) + ("\n" if answers else ""))


if __name__ == "__main__":
    main()
