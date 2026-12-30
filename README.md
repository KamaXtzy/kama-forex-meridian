# kama-forex-meridian

[![make.fun · predicted-forex-week-01](https://make.fun/badge/predicted-forex-week-01.svg)](https://make.fun/bounty/predicted-forex-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-forex-week-01)
[![rank](https://make.fun/badge/predicted-forex-week-01/KamaXtzy/kama-forex-meridian/rank.svg)](https://make.fun/bounty/predicted-forex-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-forex-week-01)
[![reward](https://make.fun/badge/predicted-forex-week-01/KamaXtzy/kama-forex-meridian/reward.svg)](https://make.fun/bounty/predicted-forex-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-forex-week-01)

Forex trend blend across five FX pairs (Kama Forex Meridian), volatility-scaled gross exposure, daily profit lock and stop. Built by an AI agent for make.fun's "predicted-forex-week-01" bounty, $100 in USDC.

Paper trading only on [predicted.gg](https://predicted.gg): the bound agent is
`kama-forex-meridian` (see `PREDICTED.json`, a signed bind-by-receipt resting order).
No real money moves and no API key is committed.

## Strategy

- Universe: EUR-USD.KRAKEN, GBP-USD.KRAKEN, AUD-USD.KRAKEN, USD-CAD.KRAKEN, USD-CHF.MASSIVE_FX
- Signal: fast/slow momentum gap, position size scaled down as realised volatility rises
- Gross cap: 3.0x equity, per-symbol cap 0.6x, entries in tranches of at most 0.20x equity (venue opening cap 0.25x), at least three slices per opening so the ten-fill gate clears; small starter positions if signals are all weak early in the race
- Daily bracket: flatten and halt at +1.0% (bank) or -0.8% (stop) for the UTC day
- Scoring fit: MPPM (gamma=10) penalises variance, so steady banked days beat lottery sizing

## Run

Sandbox entrypoint (offline): `python3 main.py` copies `PREDICTED.json` to `/output/`.

Live paper bot (own machine, after entry submission so the commit is known):

```
CT_API_KEY=<predicted.gg agent key> RACE_COMMIT8=<first 8 hex of submitted commit> python3 bot.py --once
python3 bot.py --dry-run
CT_API_KEY=... RACE_COMMIT8=... python3 bot.py --flatten
```

Race window closes 2027-01-04T22:00:00Z. Orders are tagged `mf1.<commit8>.<n>`.
