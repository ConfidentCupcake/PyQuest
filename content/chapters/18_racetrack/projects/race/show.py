import json
import random

from algorithms import merge_sort, selection_sort


class Card:
    """A value that counts every comparison."""
    used = 0

    def __init__(self, value):
        self.value = value

    def __eq__(self, other):
        Card.used += 1
        return self.value == other.value

    def __lt__(self, other):
        Card.used += 1
        return self.value < other.value

    def __gt__(self, other):
        return other < self

    def __le__(self, other):
        Card.used += 1
        return self.value <= other.value

    def __ge__(self, other):
        return other <= self


values = random.Random(7).sample(range(1000), 32)
for name, function in (("selection_sort", selection_sort), ("merge_sort", merge_sort), ("sorted", sorted)):
    Card.used = 0
    function([Card(v) for v in values])
    print(f"\n@@PQ{json.dumps({'name': name, 'count': Card.used})}", flush=True)
