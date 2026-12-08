# Bloom Filters: Party Bouncer

An interactive demo of a Bloom filter, told as a story about a bouncer with a bad memory.

## Files

- `index.html`: the Party Bouncer website. Sign guests up, check them at the door, and watch boxes light up, false positives happen, and deleting break things.
- `bouncer.py`: the same idea in plain Python. Part 1 replays the party from the slides; Part 2 measures false positives with 1,000 guests.

## Run it

- Website: open `index.html` in any browser, or turn on GitHub Pages (Settings > Pages > Deploy from branch > main).
- Python: `python bouncer.py` (no installs needed).

## The idea in one line

A Bloom filter's "no" is always right. Its "yes" only means maybe.
