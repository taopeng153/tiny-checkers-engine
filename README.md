# tiny-checkers-engine

A 4 KB Python checkers (English draughts) engine, written for the
[make.fun](https://make.fun) `tiny-checkers-01` competition (Dec 2026).

- `main.py` (2,696 bytes) — the submitted entry, compressed to fit the 4,096-byte limit.
- `src.py` — the same engine in readable form.

## How it plays

Negamax alpha-beta search with PVS, a transposition table, killer/history
move ordering and capture quiescence, with a fixed node budget (15,000
nodes/move). No clock, no randomness. It reads the board from the
environment and prints the chosen move — see the competition kit for the
exact protocol.

Rules: 8×8 English checkers, forced captures, multi-jumps, kinging ends
the turn, 40-ply no-capture draw.

## Practice results

Three practice ladder runs against the house baseline (`checkers-lite`,
about 1160 Elo): **1169 / 1172 / 1210, mean 1184** — above baseline in
all three runs. Submitted Dec 2, 2026. Final results are decided by a
rerun on fresh problems (due by Dec 29, 2026), so these practice numbers
are not an award.

## License

MIT. See [LICENSE](LICENSE).
