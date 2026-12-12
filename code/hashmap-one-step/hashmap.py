"""What happens inside users["riya"]: a tiny hash map you can read, and a race against a list.

    python hashmap.py

No installs. Python 3.8+.
"""
import timeit


class HashMap:
    """Boxes (buckets) + a hash function. Each box keeps a short list for collisions."""

    def __init__(self, size=8):
        self.boxes = [[] for _ in range(size)]
        self.count = 0

    def _box(self, key):
        # the same key always gives the same number; % keeps it inside the row of boxes
        return hash(key) % len(self.boxes)

    def put(self, key, value):
        box = self.boxes[self._box(key)]
        for pair in box:
            if pair[0] == key:          # key already there: replace the value
                pair[1] = value
                return
        box.append([key, value])        # new key (two keys in one box = a collision)
        self.count += 1
        if self.count > len(self.boxes) * 0.75:
            self._grow()                 # boxes filling up: make a bigger row

    def get(self, key):
        for k, v in self.boxes[self._box(key)]:   # look in ONE box, not everywhere
            if k == key:
                return v
        raise KeyError(key)

    def _grow(self):
        old = [pair for box in self.boxes for pair in box]
        self.boxes = [[] for _ in range(len(self.boxes) * 2)]
        self.count = 0
        for k, v in old:                 # spread everything out again
            self.put(k, v)


if __name__ == "__main__":
    users = HashMap()
    for name in ["riya", "aman", "neha", "dev", "zoya", "om", "ali", "sara"]:
        users.put(name, {"name": name})
    print("riya ->", users.get("riya"))
    print("boxes:", len(users.boxes), "| longest list in a box:", max(len(b) for b in users.boxes))

    # the race: find one phone number among 1,000,000
    n = 1_000_000
    numbers = [9_000_000_000 + i * 7 for i in range(n)]
    as_set = set(numbers)
    target = numbers[-1]   # the last one: the worst case for a list
    t_list = min(timeit.repeat(lambda: target in numbers, number=10, repeat=3)) / 10
    t_set = min(timeit.repeat(lambda: target in as_set, number=100_000, repeat=3)) / 100_000
    print(f"\nlist: {t_list * 1e3:.2f} ms   set: {t_set * 1e9:.0f} ns   -> {t_list / t_set:,.0f}x faster")
    print("(Python strings get a new random hash seed every run, so the box numbers change. That is on purpose.)")
