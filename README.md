# Bloom Filters: Party Bouncer

An interactive demo of a Bloom filter, told as a story about a bouncer with a bad memory. Sign guests up, check them at the door, and watch boxes light up, false positives happen, and deleting break things.

![Party Bouncer website showing a false positive](docs/images/website.png)

> **The idea in one line:** a Bloom filter's "no" is always right. Its "yes" only means maybe.

---

## Table of contents

- [What is a Bloom filter?](#what-is-a-bloom-filter)
- [How it works](#how-it-works)
- [The Party Bouncer story](#the-party-bouncer-story)
- [Project architecture](#project-architecture)
- [Run it](#run-it)
- [Results: false positives in practice](#results-false-positives-in-practice)
- [The math](#the-math)
- [Limits](#limits)
- [Where Bloom filters are used](#where-bloom-filters-are-used)

---

## What is a Bloom filter?

A Bloom filter is a compact data structure that answers one question: **"Have I seen this item before?"**

Instead of storing the items themselves, it stores a row of bits (the "boxes"). That makes it tiny and fast, at the cost of one tradeoff:

| Answer | Meaning | Can it be wrong? |
| --- | --- | --- |
| **No** | Definitely not in the set | Never (no false negatives) |
| **Yes** | Probably in the set | Sometimes (false positives) |

## How it works

![How a Bloom filter signs up and checks a name](docs/images/how-it-works.svg)

1. **Start empty.** An array of `m` bits, all set to 0.
2. **Add an item.** Run it through `k` hash functions ("recipes"). Each one gives a box number. Tick those boxes (set them to 1).
3. **Check an item.** Hash it the same `k` ways and look at those boxes.
   - If **any** box is empty, the item was never added. Guaranteed.
   - If **all** boxes are ticked, it was probably added, but other items may have ticked those same boxes. That's a **false positive**.

## The Party Bouncer story

The demo matches the presentation slides: 12 boxes, 3 recipes.

| Guest | Code (boxes) | Signed up? | Bouncer says |
| --- | --- | --- | --- |
| Sarah | 2, 5, 9 | Yes | Probably yes (correct) |
| Mike | 3, 7, 9 | Yes | Probably yes (correct) |
| Lucy | 1, 6, 10 | Yes | Probably yes (correct) |
| Tom | 4, 7, 10 | No | Definitely not (box 4 is empty) |
| Nina | 3, 6, 9 | No | **Probably yes (false positive!)** |

Nina never signed up, but Mike ticked 3 and 9 and Lucy ticked 6, so the bouncer lets her in.

### Why you can't delete

When Mike cancels and we erase his boxes 3, 7 and 9, we also erase box 9, which Sarah needs. Now Sarah gets turned away even though she signed up. That breaks the golden rule (no false negatives), so a basic Bloom filter never deletes.

![Cancelling Mike breaks Sarah](docs/images/website-delete.png)

## Project architecture

![Project architecture](docs/images/architecture.svg)

```
bloom-filters/
├── index.html          # Party Bouncer website (HTML + CSS + JS, single file)
├── bouncer.py          # Same Bloom filter in plain Python
├── README.md
└── docs/images/        # Screenshots, diagrams and charts for this README
```

### `index.html`: the website

A single static file, no frameworks and no build step. The script is split into three layers:

| Layer | What it does | Key functions |
| --- | --- | --- |
| 1. Bloom filter core | The actual data structure | `hash()` (FNV-1a with a seed per recipe), `codeFor()`, `signUp()`, `check()`, `cancel()` |
| 2. Drawing the page | Turns the state into what you see | `draw()`, `showCode()`, `say()`, `log()` |
| 3. Buttons and settings | Handles clicks and sliders | Sign up, Check, Cancel, Load the slide party, Empty the board, sliders for boxes (`m`) and recipes (`k`) |

Details worth knowing:

- **Hashing:** one FNV-1a hash, made into `k` different "recipes" by giving each a different seed (`r * 7919`).
- **Slide mode:** when the board is 12 boxes and 3 recipes, the five slide names use fixed codes so the live demo matches the slides exactly.
- **Teaching view:** each box remembers who ticked it, only so the page can show names under the boxes. The bouncer logic itself only ever asks "ticked or empty?"
- **Live stats:** "chance a stranger gets in" is `(ticked boxes / total boxes) ^ k`.
- Works on phones and in dark mode.

<p align="center"><img src="docs/images/website-mobile.png" alt="Party Bouncer on a phone in dark mode" width="280"></p>

### `bouncer.py`: the Python version

Standard library only (`hashlib`, `math`, `random`).

- **`BloomFilter`**: a list of bits plus `k` hash functions. Each recipe is SHA-256 of `"{seed}:{name}"`, taken modulo the number of boxes.
- **`SlideBloomFilter`**: a subclass that only overrides `code_for()` to use the codes from the slides. Signing up and checking are inherited unchanged, which shows the hash function is the only moving part.
- **Part 1** replays the slide party in the terminal, including the deletion bug.
- **Part 2** signs up 1,000 real guests, tests 10,000 strangers, and compares the measured false positive rate to the formula. It also asserts that every real guest always gets in.

## Run it

**Website**

- Open `index.html` in any browser, or
- Turn on GitHub Pages: Settings > Pages > Deploy from branch > `main`.

**Python** (no installs needed)

```bash
python bouncer.py
```

Sample output from Part 2:

```
   Boxes  Recipes   Strangers let in   Formula says
    1000        3            83.850%        85.795%
   10000        3             1.620%         1.741%
   10000        7             0.960%         0.819%
  100000        3             0.000%         0.003%

Every real guest got in every time. Only strangers were ever wrong.
```

## Results: false positives in practice

Using `bouncer.py` with 1,000 guests and 5,000 strangers, across different board sizes and numbers of recipes:

![False positive rate measured vs formula](docs/images/false-positives.png)

What it shows:

- The measured dots sit right on the formula lines, so the math predicts real behavior well.
- More boxes always means fewer false positives.
- More recipes is **not** always better. With a small board, `k = 7` fills the boxes too fast and does worse than `k = 3`. With a big board, `k = 7` wins.

## The math

For `n` items, `m` bits and `k` hash functions:

| Quantity | Formula |
| --- | --- |
| False positive rate | `p ≈ (1 − e^(−kn/m))^k` |
| Best number of hashes | `k = (m / n) × ln 2 ≈ 0.7 × (m / n)` |
| Bits needed for a target rate `p` | `m = −n × ln(p) / (ln 2)²` |

Rules of thumb: about **9.6 bits per item** gives a 1% false positive rate, and about **14.4 bits per item** gives 0.1%. That holds no matter how big each item is.

## Limits

- **No deleting.** Clearing a bit can erase other items (see the Mike and Sarah example). A *counting* Bloom filter fixes this with small counters instead of single bits.
- **No listing.** It can only answer yes or no. You can't get the items back out.
- **Fixed size.** As it fills up, the false positive rate climbs. Size it for the number of items you expect.

## Where Bloom filters are used

- **Weak password checks:** load millions of leaked passwords into a few megabytes and reject them instantly.
- **Spam and malicious URL filters:** quick first check before an expensive lookup.
- **Databases** (Cassandra, RocksDB, HBase): skip disk reads for keys that definitely don't exist.
- **Caches and CDNs:** avoid caching items that are only requested once.

---

Built by [William Mahunda](https://github.com/William-franklyn).
