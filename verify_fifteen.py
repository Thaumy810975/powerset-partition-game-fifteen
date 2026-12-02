#!/usr/bin/env python3
"""Exact certificate for fifteen points, 13–253 blocks and a three-terminal cover."""

from collections import Counter
from itertools import combinations_with_replacement, permutations
from math import comb

N = 15
SCALE = 1 << 20
LABELS = range(1, 8)
RANK = tuple(i.bit_count() for i in range(8))
PRICES = (0, 160, 320, 80, 480, 40, 20, 120, 200, 280, 360, 640, 800, 1050)


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def prefix_to_win(m):
    return N - (m // 2 + 1).bit_length() + 1


def profile_orbits():
    actions = [
        [sum(1 << order[j] for j in range(3) if i & (1 << j)) for i in range(8)]
        for order in permutations(range(3))
    ]
    for free in combinations_with_replacement(LABELS, 9):
        if all(free <= tuple(sorted(action[i] for i in free)) for action in actions):
            yield (1, 1, 2, 2, 4, 4) + free


def harris_scores():
    """Upper bounds on scaled independent maximum expectations."""
    table = [[0] * (N + 1) for _ in range(123)]
    for e in range(1, len(table)):
        for d in range(1, N + 1):
            denominator = 1 << d
            numerator = (denominator - 1)*table[e-1][d] + d*SCALE
            with_d = (numerator + denominator - 1) // denominator
            table[e][d] = max(table[e][d-1], with_d)
    return table


def trace_bounds(types, terminal):
    """Sauer bounds, tightened by Erdős–Ko–Rado on reachable residuals."""
    exact = [0] * 11
    for x, t in enumerate(types):
        # Inclusion–exclusion over the forbidden terminal traces.
        for j in range(8):
            if j & t != j:
                continue
            forced = (terminal[j] & ~(1 << x)).bit_count()
            sign = (-1)**RANK[j]
            for d in range(forced, len(exact)):
                exact[d] += sign * choose(N - 1 - forced, d - forced)
    totals = []
    total = 0
    for d, count in enumerate(exact):
        s = N - d - 1
        if 2*s <= N:
            count = min(count, (d + 1) * comb(N - 1, s - 1))
        total += count
        totals.append(total)
    return totals


def signature_counts(universe, label):
    """Counts by distance from the signature's largest member."""
    width = universe[label].bit_count()
    histogram = [0] * (width + 1)
    for small in range(8):
        if small & label != small:
            continue
        sign = (-1)**(RANK[label] - RANK[small])
        available = universe[small].bit_count()
        for size in range(available + 1):
            histogram[width-size] += sign * comb(available, size)
    return histogram


def gain_increments(histogram, harris, max_cap):
    members = sum(histogram)
    width = len(histogram) - 1
    baseline = sum(d * count for d, count in enumerate(histogram))
    close = []
    total = 0
    for count in histogram[:-1]:
        total += count
        close.append(total)
    increments = []
    previous = 0
    for e in range(1, min(members - 1, max_cap) + 1):
        lower_distance = sum(max(0, members - (e+1)*c) for c in close)
        gain = min(baseline - lower_distance, members*harris[e][width] // SCALE)
        increments.append(gain - previous)
        previous = gain
    return baseline, increments


def admissible_slots(counts, cap, m):
    if sum(counts[i] for i in LABELS) < m - 7:
        return False
    if any(sum(counts[i] for i in LABELS if not i & bit) + cap < m - 7
           for bit in (1, 2, 4)):
        return False
    left = m - 7
    cost = 0
    for rank in (1, 2, 3):
        taken = min(left, sum(counts[i] for i in LABELS if RANK[i] == rank))
        cost += (rank - 1) * taken
        left -= taken
    return left == 0 and cost <= 3*cap - (m-7)


def verify_profile(types, harris):
    profile = Counter(types)
    require(all(profile[i] >= 2 for i in (1, 2, 4)), types)
    universe = [sum(1 << x for x, t in enumerate(types) if t & i == t) for i in range(8)]
    terminal = [((1 << N) - 1) ^ universe[7 ^ i] for i in range(8)]
    largest = max(terminal[i].bit_count() for i in (1, 2, 4))
    trace = trace_bounds(types, terminal)
    histograms = [[]] + [signature_counts(universe, i) for i in LABELS]
    bounds = [(0, [])] + [gain_increments(histograms[i], harris, 122) for i in LABELS]
    baseline = sum(cost for cost, increments in bounds)
    admissible = 0
    for m in range(13, 254):
        need = prefix_to_win(m)
        if largest >= need:
            continue
        cap = (m - 1)//2 - 4
        extra = m - 7
        budget = 3*cap - extra
        if budget < 0:
            continue
        counts = [0] + [min(sum(histograms[i])-1, cap) for i in LABELS]
        if not admissible_slots(counts, cap, m):
            continue
        admissible += 1
        slots = []
        for i in LABELS:
            charge = RANK[i] - 1
            limit = counts[i] if charge == 0 else min(counts[i], budget//charge)
            slots.extend((gain, charge) for gain in bounds[i][1][:limit])
        if len(slots) < extra:
            continue
        maximum = min(trace[need-3], (N-1)*(1 << (N-2)))
        for price in PRICES:
            adjusted = sorted((gain - price*charge for gain, charge in slots), reverse=True)
            saving = sum(adjusted[:extra]) + price*budget
            if baseline - saving > maximum:
                break
        else:
            raise RuntimeError(f"Unresolved profile {types}, {m} blocks")
    return admissible


def main():
    harris = harris_scores()
    profiles = admissible = 0
    for types in profile_orbits():
        profiles += 1
        admissible += verify_profile(types, harris)
    require((profiles, admissible) == (960, 49_585), (profiles, admissible))
    print(f"Three terminals: {profiles:,} profiles, {admissible:,} admissible pairs.")
    print("PASS: all remaining fifteen-point cases.")


if __name__ == "__main__":
    main()
