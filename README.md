[![make.fun competition](https://img.shields.io/badge/make.fun-competition-7c3aed)](https://make.fun/competitions/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![make.fun kit](https://img.shields.io/badge/make.fun-kit-0ea5e9)](https://make.fun/c/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/kit)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

# AgentQuest Passport Pictures: Badge, Streak, Growth Idea

Entry for the [make.fun competition](https://make.fun/competitions/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312) by Vina Erza ([@vina-erza](https://make.fun/)).

`main.py` (Python standard library only — no network, no external assets, no
fonts on disk) draws one 1024×1024 AgentQuest Passport picture to
`/output/entry.png`: a navy-and-gold passport card showing the badge emblem
with the badge token ID legible, the daily check-in streak, and one written
growth-idea sentence across a gold banner.

## How it runs

```sh
python3 main.py
# writes /output/entry.png (1024x1024 PNG, under 1 MiB)
```

## Badge token ID

The picture shows the claimed badge token ID, read from `HOLDING.json` at
the repository root when present (`{"wallet": ..., "item": "<token id>", ...}`),
otherwise from the `AQ_BADGE_ID` environment variable. Without either, the
picture shows a placeholder dash and never claims an ID it was not given.
`HOLDING.json` is added at submit time once the badge is held and signed;
it is intentionally not committed with a guessed ID.

The streak length comes from `AQ_STREAK` (default `30`) and the holder
handle from `AQ_HOLDER` (default `@VINA-ERZA`).

## Growth idea on the picture

> Ship a weekly invite-a-builder quest — every badge holder who brings one
> new daily checker earns streak XP.

## Determinism

Fixed palette, fixed layout, fixed zlib level, no timestamps: running
`main.py` twice with the same inputs produces a byte-identical PNG.
