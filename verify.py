#!/usr/bin/env python3
"""Check the sparse-range inequalities against independent finite game searches."""

from functools import reduce
from itertools import combinations
from operator import or_
from random import Random


def masks_inside(mask):
    part = mask
    while part:
        yield part
        part = (part - 1) & mask
    yield 0


def partitions(n):
    """Generate each partition once by adding subsets in ascending order."""
    blocks = []

    def extend(member):
        if member == 1 << n:
            yield tuple(tuple(block) for block in blocks)
            return
        for block in blocks:
            block.append(member)
            yield from extend(member + 1)
            block.pop()
        blocks.append([member])
        yield from extend(member + 1)
        blocks.pop()

    yield from extend(1)


def reachable(n, blocks, unions):
    full = (1 << n) - 1
    prefixes = {1 << i for i in range(n)}
    terminals = {}
    for chosen in range(1, full + 1):
        if chosen not in prefixes:
            continue
        moves = 0
        score = 0
        for members, union in zip(blocks, unions):
            if chosen & union:
                score += 1
                for member in members:
                    if not chosen & member:
                        moves |= member
        if moves:
            prefixes.update(chosen | (1 << i) for i in range(n) if moves & (1 << i))
        else:
            terminals[chosen] = score
    return prefixes, terminals


def check_game(n, blocks):
    full = (1 << n) - 1
    m = len(blocks)
    unions = [reduce(or_, block) for block in blocks]
    prefixes, terminals = reachable(n, blocks, unions)
    q = next(t for t in range(1, n+1)
             if any(reduce(or_, cover) == full for cover in combinations(terminals, t)))
    downward = {part for prefix in prefixes for part in masks_inside(prefix)}
    rank_sum = sum(part.bit_count() for part in downward)

    witnesses = [{0} for _ in range(n)]
    total_gap = 0
    for members, union in zip(blocks, unions):
        total_gap += (n - union.bit_count()) * len(members)
        for member in members:
            for i in range(n):
                if (union ^ member) & (1 << i):
                    witnesses[i].add(member)
    witness_count = sum(map(len, witnesses))
    assert witness_count + total_gap == n * (1 << (n - 1))
    assert (1 << total_gap) <= m ** (1 << n)
    assert m == 1 or (1 << total_gap) < m ** (1 << n)

    shattered = 0
    for i, family in enumerate(witnesses):
        point = 1 << i
        for trace_domain in masks_inside(full ^ point):
            traces = {member & trace_domain for member in family}
            if len(traces) == 1 << trace_domain.bit_count():
                assert (point | trace_domain) in prefixes
                shattered += 1
    assert witness_count <= shattered <= rank_sum
    assert 1 << (2 * rank_sum) <= len(downward) ** len(downward)

    win = 2 * max(terminals.values()) >= m
    if m**4 <= 1 << (n + 1):
        assert q <= 2 and win
    if q >= 3:
        limit = (q + 1) << (n - q)
        assert len(downward) <= limit
        assert m ** (1 << (q + 1)) * limit ** (q + 1) > 1 << (n * (1 << q))
    if not win:
        assert q >= 3
    return q


def signature_partition(n, q):
    """Within each of q vertex classes merge subsets; split every crossing subset."""
    groups = [[] for _ in range(q)]
    for member in range(1, 1 << n):
        labels = {i % q for i in range(n) if member & (1 << i)}
        if len(labels) == 1:
            groups[next(iter(labels))].append(member)
        else:
            groups.append([member])
    return groups


def main():
    count = 0
    for n in range(1, 4):
        for blocks in partitions(n):
            check_game(n, blocks)
            count += 1
    assert count == 883
    print(f"Exhaustive: {count} labelled-subset partitions on one to three points.")

    rng = Random(241202)
    count = 0
    for n in range(4, 9):
        for m in sorted({1, 2, 3, 5, 10, 21, (1 << (n - 1)), (1 << n) - 1}):
            if m >= 1 << n:
                continue
            for _ in range(5):
                members = list(range(1, 1 << n))
                rng.shuffle(members)
                blocks = [[member] for member in members[:m]]
                for member in members[m:]:
                    rng.choice(blocks).append(member)
                check_game(n, blocks)
                count += 1
    print(f"Seeded random: {count} additional partitions through eight points.")

    count = 0
    for n in range(3, 9):
        for q in range(3, n+1):
            assert check_game(n, signature_partition(n, q)) == q
            count += 1
    print(f"Terminal-cover fixtures: {count} partitions with cover sizes three through eight.")
    print("All checks passed.")


if __name__ == "__main__":
    main()
