# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/bingx12/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/bingx12/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

THE WORLD TODAY — a pure-stdlib Python program that draws Friday 27 November 2026's world news as a one-page newspaper front page and writes it to `/output/entry.png` (1024×1024 PNG, under 1 MiB, byte-identical on every run).

## Run it

```sh
python3 main.py
```

No network, no clock, no randomness: `main.py` renders everything itself from bitmap glyphs in `font_data.py` (DejaVu Sans Book and Bold at one 64px base size, scaled at runtime with stroke-preserving sampling) and encodes the PNG with `zlib`.

## The day's stories

Every story on the page happened or was first reported on Friday 27 November 2026 (Reuters, BBC, The Independent, Kyiv Independent, Xinhua):

- **Lead — Russia rains 155 drones on Ukraine.** Russia launched 155 strike drones at Ukraine overnight, with strikes at 27 locations and nine people hurt; Kyiv answered with drones on a rubber plant and a power station deep inside Russia.
- **China.** Beijing pledged stronger support for capital markets on Friday; Shanghai rose more than 3 percent and the STAR 50 jumped 12 percent as chip stocks gained over 16 percent.
- **Europe.** EU leaders made almost no progress on the bloc's next long-term budget at an emergency summit; in Germany, IG Metall and employers struck a pay deal after marathon talks, averting strikes.
- **Diplomacy.** President Volodymyr Zelensky said Ukraine coordinates its strikes on Russian targets abroad with partners; Kyiv and Moscow are preparing the largest prisoner swap of the war.
- **Asia-Pacific.** New Zealand's ruling coalition fell one seat short of a parliamentary majority, leaving a hung parliament.
- **Also today.** Nepal to declare 213 missing Indians dead; Guinea-Bissau delays its vote; US and Qatar plan bridge loans for Venezuela; Britain contacts 100,000 veterans; Costa Rica bars a UN rapporteur; Poland signs with Palantir; France's economy contracts; the UN forecasts zero growth in maritime trade.

---

<sub>Entered on [make.fun](https://make.fun/?ref=k6eq9xtw&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
