import math
import hashlib


class BloomFilter:
    def __init__(self, n, p):
        self.n = n
        self.p = p
        self.m = math.ceil(-(n * math.log(p)) / (math.log(2) ** 2))
        self.k = max(1, round((self.m / n) * math.log(2)))
        self.bits = bytearray((self.m + 7) // 8)

    def _indices(self, item):
        d = hashlib.blake2b(item.encode(), digest_size=16).digest()
        h1 = int.from_bytes(d[:8], "little")
        h2 = int.from_bytes(d[8:], "little") | 1
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    def add(self, item):
        for idx in self._indices(item):
            self.bits[idx >> 3] |= 1 << (idx & 7)

    def contains(self, item):
        return all(self.bits[idx >> 3] & (1 << (idx & 7))
                   for idx in self._indices(item))

    def memoria_bytes(self):
        return len(self.bits)