"""
Party Bouncer: a tiny Bloom filter demo.

Part 1 uses the exact same guests and codes as the slides
(Sarah 2,5,9 / Mike 3,7,9 / Lucy 1,6,10), so the class can follow along.
Part 2 uses real hash functions and 1,000 guests to measure false positives.

Run it with:  python bouncer.py
"""

import hashlib
import math
import random


class BloomFilter:
    """A row of boxes (bits) plus a few recipes (hash functions)."""

    def __init__(self, num_boxes, num_recipes):
        self.num_boxes = num_boxes
        self.num_recipes = num_recipes
        self.boxes = [0] * num_boxes  # every box starts empty (0)

    def code_for(self, name):
        """Turn a name into box numbers using real hash functions.

        We make several "recipes" from one hash (sha256) by adding a
        different number (the seed) to the name each time.
        Same name in, same numbers out, every time.
        """
        positions = []
        for seed in range(self.num_recipes):
            text = f"{seed}:{name}".encode()
            number = int(hashlib.sha256(text).hexdigest(), 16)
            positions.append(number % self.num_boxes)  # fit it into our boxes
        return positions

    def sign_up(self, name):
        """Signing up = tick every box in this name's code."""
        for box in self.code_for(name):
            self.boxes[box] = 1

    def check(self, name):
        """Checking at the door.

        Any box empty  -> definitely NOT on the list (returns False)
        All boxes ticked -> PROBABLY on the list (returns True)
        """
        return all(self.boxes[box] == 1 for box in self.code_for(name))

    def show_board(self, highlight=()):
        """Print the boxes. Ticked boxes show [X], empty ones [ ].
        Boxes we are checking get arrows underneath."""
        top = ""
        bottom = ""
        for i, value in enumerate(self.boxes):
            label = str(i + 1)  # show boxes as 1, 2, 3... like the slides
            mark = "X" if value else " "
            top += f" {label:>2}[{mark}]"
            bottom += "    ^ " if i in highlight else "      "
        print(top)
        if highlight:
            print(bottom)


class SlideBloomFilter(BloomFilter):
    """Same Bloom filter, but the codes are the ones from the slides.

    Only the recipe changes. Signing up and checking work exactly
    the same as the real one above.
    """

    SLIDE_CODES = {
        "Sarah": [2, 5, 9],
        "Mike": [3, 7, 9],
        "Lucy": [1, 6, 10],
        "Tom": [4, 7, 10],   # never signs up
        "Nina": [3, 6, 9],   # never signs up, but gets in by bad luck
    }

    def code_for(self, name):
        # Slides count boxes from 1, Python lists count from 0, so subtract 1.
        return [box - 1 for box in self.SLIDE_CODES[name]]


def door(bouncer, name, really_signed_up):
    code = [box + 1 for box in bouncer.code_for(name)]
    print(f"\n{name} arrives. Code: {code}")
    bouncer.show_board(highlight=bouncer.code_for(name))
    if bouncer.check(name):
        verdict = "PROBABLY on the list. Come in."
        if not really_signed_up:
            verdict += "   <-- WRONG! False positive."
    else:
        verdict = "DEFINITELY NOT on the list. Go home."
    print(f"Bouncer: {verdict}")


def part_one_slides():
    print("=" * 70)
    print("PART 1: The party from the slides (12 boxes, 3 recipes)")
    print("=" * 70)

    bouncer = SlideBloomFilter(num_boxes=12, num_recipes=3)
    print("\nEmpty board:")
    bouncer.show_board()

    for guest in ["Sarah", "Mike", "Lucy"]:
        bouncer.sign_up(guest)
        code = [box + 1 for box in bouncer.code_for(guest)]
        print(f"\n{guest} signs up and ticks boxes {code}:")
        bouncer.show_board()

    print("\n--- Party night ---")
    door(bouncer, "Sarah", really_signed_up=True)
    door(bouncer, "Tom", really_signed_up=False)
    door(bouncer, "Nina", really_signed_up=False)

    print("\n--- Why we can't delete ---")
    print("Mike cancels. We erase his boxes 3, 7 and 9...")
    for box in bouncer.code_for("Mike"):
        bouncer.boxes[box] = 0
    bouncer.show_board()
    print("But box 9 was Sarah's too!")
    door(bouncer, "Sarah", really_signed_up=True)
    print("Sarah signed up, but got a NO. That breaks the golden rule.")


def part_two_real():
    print("\n" + "=" * 70)
    print("PART 2: A real party (1,000 guests, real hash functions)")
    print("=" * 70)

    guests = [f"guest{i}" for i in range(1000)]
    strangers = [f"stranger{i}" for i in range(10000)]

    print(f"\n{'Boxes':>8} {'Recipes':>8} {'Strangers let in':>18} {'Formula says':>14}")
    for num_boxes, num_recipes in [(1000, 3), (10000, 3), (10000, 7), (100000, 3)]:
        bouncer = BloomFilter(num_boxes, num_recipes)
        for g in guests:
            bouncer.sign_up(g)

        # Golden rule check: every real guest must get in.
        assert all(bouncer.check(g) for g in guests), "A real guest was turned away!"

        wrong = sum(bouncer.check(s) for s in strangers)
        measured = wrong / len(strangers) * 100
        # Standard estimate: (1 - e^(-k*n/m))^k
        formula = (1 - math.exp(-num_recipes * len(guests) / num_boxes)) ** num_recipes * 100
        print(f"{num_boxes:>8} {num_recipes:>8} {measured:>17.3f}% {formula:>13.3f}%")

    print("\nEvery real guest got in every time. Only strangers were ever wrong.")


if __name__ == "__main__":
    part_one_slides()
    part_two_real()
