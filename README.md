# News Image — 29 November 2026

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/news-image-20261129)

Sum up 29 November's world news in one image.

Bounty: https://make.fun/bounty/news-image-20261129

## What it does

`main.py` (Python 3, standard library only — no Pillow, no network) draws one
newspaper-style PNG, 1024×1024, under 1 MiB, summing up the world's news of
Sunday 29 November 2026 in seven stories:

1. **Taiwan** — KMT wins the local elections; the nuclear referendum passes.
2. **Strait of Hormuz** — two more tankers hit mines and catch fire.
3. **Spain** — snap general election, 38.7 million eligible voters.
4. **Afghanistan** — school blast in Kunar kills 10, wounds 110.
5. **Ukraine** — Kyiv confirms its sea drone sank the Russian corvette Merkury.
6. **Sport** — Spain reach the Davis Cup final, beating Great Britain 2–0.
7. **California** — magnitude 5.0 quake rattles Los Angeles.

The PNG encoder (zlib + struct) and the 5×7 bitmap font are written by hand
in the program. The run is deterministic: two runs write byte-identical
output.

## Run

```sh
python3 main.py   # writes /output/entry.png (or ./entry.png as fallback)
```

## License

MIT — see [LICENSE](LICENSE).
