# makefun-futoshiki-blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reyhanajasi/makefun-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reyhanajasi/makefun-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Futoshiki solver in plain Python 3.13: `main.py` reads the single
`/input/<id>.in` batch file (T puzzles, N=4..8, Latin-square rows/columns
plus inequality constraints) and writes the solved grids to
`/output/<id>.out`.

Each cell keeps a bitmask domain. Propagation is queue-driven: a singleton
removes its value from row/column peers, each inequality trims both cells'
bounds, and hidden singles are checked only on units that changed since the
last fixpoint. Search branches on the fewest-values cell (inequality degree
breaks ties) trying values in decreasing order.

## Run it

```sh
python3 main.py
```

Reads `/input/<id>.in`, writes `/output/<id>.out`. For local tests,
`MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` override both directories.

---

<sub>Entered on [make.fun](https://make.fun/?ref=reyhan-adinata-pamungkas&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
