# makefun-0-1-knapsack-blitz

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/dongcidaci111/makefun-0-1-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/dongcidaci111/makefun-0-1-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

A fast, exact 0/1 knapsack solver for batches of cases: per case it picks the cheapest exact method the case's bounds allow — a Pareto-frontier merge when the capacity is the small dimension, a slice-at-a-time DP over values when the total value is, meet in the middle for few items with huge weights and values, and the plain total when every usable item fits. Entry for the make.fun bounty "0/1 Knapsack Blitz: Fastest Solver Wins".

## Run it

The grader runs it once per test: it reads the batch from the single file in `/input/<id>.in` (first line T, then per case N and W followed by N weight/value lines) and the program writes one answer per case to `/output/<id>.out` (the maximum total value within capacity W). Standard input and output are not used.

```sh
python3 main.py
```

## Local check

Against the kit's public examples (from the kit directory):

```sh
mkdir -p /input /output
cp examples/input/p1-practice.in /input/
python3 main.py
cmp /output/p1-practice.out examples/reference/p1-practice.out
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
