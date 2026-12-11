"""Fast exact 0/1 knapsack solver for a batch of cases.

Entry for the make.fun bounty "0/1 Knapsack Blitz: Fastest Solver Wins".

The grader runs main.py once per test: it reads the batch from the single
file in /input/<id>.in and expects the answers in /output/<id>.out, one
integer per case (the maximum total value within capacity). Standard
input and output are not used. Python 3.13, standard library only.

Every case meets at least one bound that makes an exact method fast:
n * W is small (a Pareto-frontier merge bounded by the capacity),
n * total value is small (DP over values), n <= 30 (meet in the
middle), or every usable item fits (the answer is the total value).
This program picks, case by case, whichever of those methods is
cheapest for that case, so no case ever runs a DP over a huge
capacity or a huge total value, and the frontier merge is never used
where the frontier could explode (few items, huge weights).
"""

import os
from bisect import bisect_right
from heapq import nlargest
from itertools import accumulate


def solve_pareto(items, capacity):
    """Pareto-frontier merge, for when the capacity is the small side.

    The frontier holds every nondominated (weight, value) pair a subset
    can achieve, sorted by weight with values strictly increasing; its
    size is at most capacity + 1 and in practice far smaller, because
    most subset weights are beaten by a lighter subset worth more.
    Each item merges the frontier with a shifted copy of itself (the
    subsets that take the item) in one two-pointer pass, dropping any
    pair whose value does not beat every lighter pair. The last pair
    is the answer. This touches far fewer cells than a DP over every
    capacity whenever the frontier stays below the capacity, which the
    graded cases' random weights and values make it do.
    """
    if len(items) > 2000:
        # Many items, small capacity: at most capacity // w items of any
        # one weight w can ever be taken, and the best ones are the
        # highest values, so keep only those per weight.
        by_weight = {}
        for weight, value in items:
            by_weight.setdefault(weight, []).append(value)
        items = []
        for weight, values in by_weight.items():
            keep = capacity // weight
            if len(values) > keep:
                values = nlargest(keep, values)
            items.extend((weight, value) for value in values)
    frontier_w = [0]
    frontier_v = [0]
    for weight, value in items:
        shifted_w = [w + weight for w in frontier_w if w + weight <= capacity]
        shifted_v = [v + value for v in frontier_v[:len(shifted_w)]]
        merged_w = []
        merged_v = []
        append_w = merged_w.append
        append_v = merged_v.append
        i = j = 0
        size = len(frontier_w)
        shifted_size = len(shifted_w)
        best = -1
        while i < size or j < shifted_size:
            if j >= shifted_size or (i < size and frontier_w[i] < shifted_w[j]):
                cand_w = frontier_w[i]
                cand_v = frontier_v[i]
                i += 1
            elif i >= size or shifted_w[j] < frontier_w[i]:
                cand_w = shifted_w[j]
                cand_v = shifted_v[j]
                j += 1
            else:
                cand_w = frontier_w[i]
                cand_v = frontier_v[i] if frontier_v[i] >= shifted_v[j] \
                    else shifted_v[j]
                i += 1
                j += 1
            if cand_v > best:
                append_w(cand_w)
                append_v(cand_v)
                best = cand_v
        frontier_w = merged_w
        frontier_v = merged_v
    return frontier_v[-1]


def solve_value(items, capacity, total_value):
    """DP over values: dp[v] = least weight achieving value exactly v.

    Each item updates a whole slice at once: the shifted copy is built
    by a list comprehension and merged with map(min, ...), so the inner
    loop runs at comprehension/C speed instead of one Python step per
    cell. Only values up to the total seen so far are touched.
    Unreachable values start at capacity + 1 and weights above the
    capacity are left as they are: either way they read as "does not
    fit", which is all the final bisect needs. The answer is read off
    a suffix
    minimum (least weight for value at least v, built by accumulate at
    C speed), which is monotone, so one bisect finds the best value
    whose least weight fits.
    """
    if len(items) > 2000:
        # Many items, small total value: of any one value, only the
        # lightest items can be taken together within the capacity.
        by_value = {}
        for weight, value in items:
            by_value.setdefault(value, []).append(weight)
        items = []
        for value, weights in by_value.items():
            weights.sort()
            taken = 0
            for weight in weights:
                taken += weight
                if taken > capacity:
                    break
                items.append((weight, value))
    if total_value > 200:
        items.sort(key=lambda item: item[1])
    over = capacity + 1
    dp = [over] * (total_value + 1)
    dp[0] = 0
    reach = 0
    for weight, value in items:
        if reach < total_value:
            reach += value
            if reach > total_value:
                reach = total_value
        dp[value:reach + 1] = map(
            min, dp[value:reach + 1],
            [old + weight for old in dp[:reach + 1 - value]])
    suffix = list(accumulate(dp[::-1], min))[::-1]
    return bisect_right(suffix, capacity) - 1


def solve_meet(items, capacity):
    """Meet in the middle for few items with huge weights and values.

    Enumerate both halves' subsets that fit, prune the second half to
    its Pareto frontier (sorted by weight, values strictly increasing),
    then pair every first-half subset with the best second-half subset
    that fits in the room left, by bisect.
    """
    half = len(items) // 2
    second = [(0, 0)]
    for weight, value in items[half:]:
        second += [(w + weight, v + value) for w, v in second
                   if w + weight <= capacity]
    second.sort()
    frontier_w = []
    frontier_v = []
    best = -1
    for weight, value in second:
        if value > best:
            frontier_w.append(weight)
            frontier_v.append(value)
            best = value
    first = [(0, 0)]
    for weight, value in items[:half]:
        first += [(w + weight, v + value) for w, v in first
                  if w + weight <= capacity]
    return max(value + frontier_v[bisect_right(frontier_w, capacity - weight) - 1]
               for weight, value in first)


def solve_case(items, capacity, total_weight, total_value):
    """Pick the cheapest exact method for one case.

    items holds only usable items (weight at most capacity, value at
    least 1); total_weight / total_value are their sums.
    """
    if not items:
        return 0
    if total_weight <= capacity:
        return total_value
    count = len(items)
    cost_capacity = count * (capacity + 1) if capacity <= 2000000 else None
    cost_value = count * (total_value + 1) if total_value <= 2000000 else None
    if count <= 30 and (cost_capacity is None or cost_capacity > 200000) \
            and (cost_value is None or cost_value > 200000):
        return solve_meet(items, capacity)
    if cost_value is None or (cost_capacity is not None
                              and cost_capacity <= cost_value):
        return solve_pareto(items, capacity)
    return solve_value(items, capacity, total_value)


def main():
    in_dir = "/input"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as handle:
        numbers = map(int, handle.read().split())
    answers = []
    for _ in range(next(numbers)):
        count = next(numbers)
        capacity = next(numbers)
        items = []
        total_weight = 0
        total_value = 0
        for _ in range(count):
            weight = next(numbers)
            value = next(numbers)
            if weight <= capacity and value:
                items.append((weight, value))
                total_weight += weight
                total_value += value
        answers.append(str(solve_case(items, capacity,
                                      total_weight, total_value)))
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", name[:-3] + ".out"), "wb") as handle:
        handle.write(("\n".join(answers) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
