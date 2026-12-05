

class SymbolTable:
    def __init__(self, size=37):
        self.size = size
        self.buckets = [[] for _ in range (size)]

    def hashFunction(self, key):
        h = 0
        for ch in str(key):
            h = (h * 31 + ord(ch)) % self.size
        return h

    def addToTable(self, key):
        pos = self.find(key)
        if pos is not None:
            return pos

        idx = self.hashFunction(key)
        self.buckets[idx].append(key)
        return idx, len(self.buckets[idx]) - 1

    def find(self, key):
        idx = self.hashFunction(key)
        for i, k in enumerate(self.buckets[idx]):
            if k == key:
                return idx, i
        return None

    def __str__(self):
        lines = []
        lines.append(f"{'Bucket':<12} {'Position':<12} {'Value':<20}")
        lines.append("-" * 44)

        for idx, bucket in enumerate(self.buckets):
            for i, value in enumerate(bucket):
                lines.append(f"{idx:<12} {i:<12} {str(value):<20}")

        return "\n".join(lines)


