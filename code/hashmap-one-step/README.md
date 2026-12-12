# hashmap-one-step

What happens inside `users["riya"]`, in about 40 lines of Python you can read.

```
python hashmap.py
```

No installs. Python 3.8+.

It does two things:

1. **A tiny hash map.** A row of boxes, a hash function that turns a key into a box number, a short list per box for
   collisions, and a bigger row when the boxes fill up (more than 3 keys per 4 boxes). This is the same idea as Python's
   `dict` and Java's `HashMap`, without their speed tricks.
2. **A race.** Finds one phone number among 1,000,000: a list checks them one by one, a set jumps to one box.
   On my laptop: list 4.99 ms, set 27 ns, about 190,000 times faster. Your numbers will differ.

"One step" is the **average**. If many keys land in the same box, that box's list gets long and lookups slow down.
That is why the map grows, and why Python mixes a random seed into string hashes every run.
