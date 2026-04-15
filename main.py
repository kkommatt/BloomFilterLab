import random
import math
import logging

# =====================================
# Logging configuration
# =====================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    datefmt="%H:%M:%S"
)


# =====================================
# Bloom Filter class
# =====================================
class BloomFilter:
    def __init__(self, size, k):
        self.size = size  # size of bit array (m)
        self.k = k        # number of hash functions
        self.bit_array = [0] * size
        self.elements = 0

    def _hashes(self, item):
        """Generate k hash values"""
        return [hash((item, i)) % self.size for i in range(self.k)]

    def add(self, item):
        """Add element to filter"""
        for h in self._hashes(item):
            self.bit_array[h] = 1
        self.elements += 1
        logging.info(f"ADD  {item}")

    def check(self, item):
        """Check element (True = maybe, False = definitely not)"""
        result = all(self.bit_array[h] == 1 for h in self._hashes(item))
        logging.info(f"CHECK  {item} | result={result}")
        return result

    @property
    def fill_ratio(self):
        """Fraction of bits set to 1"""
        return sum(self.bit_array) / self.size


# =====================================
# Experiment: False positive probability
# =====================================
def false_positive_test(n, m, k, test_size=1000):
    """
    n - number of inserted elements
    m - filter size
    k - number of hash functions
    """
    # Suppress per-element logging during bulk experiments
    old_level = logging.root.level
    logging.root.setLevel(logging.WARNING)

    bf = BloomFilter(m, k)
    inserted = set(random.sample(range(1, 100_000), n))

    for x in inserted:
        bf.add(x)

    false_positives = 0
    tests = 0
    while tests < test_size:
        x = random.randint(1, 100_000)
        if x in inserted:
            continue
        if bf.check(x):
            false_positives += 1
        tests += 1

    logging.root.setLevel(old_level)
    return false_positives / test_size


# =====================================
# Find optimal k
# =====================================
def find_optimal_k(n, m):
    print("\nSearching optimal k...\n")

    best_k = 1
    best_fp = float("inf")

    for k in range(1, 21):
        fp = false_positive_test(n, m, k)
        print(f"  k={k:2d}  false positive rate = {fp:.4f}")

        if fp < best_fp:
            best_fp = fp
            best_k = k

    return best_k, best_fp


# =====================================
# Input helpers
# =====================================
def read_positive_int(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
            print("Value must be > 0")
        except ValueError:
            print("Invalid input, please enter an integer")


# =====================================
# Sanity check
# =====================================
def warn_if_saturated(n, m, k):
    """Warn user if filter parameters will cause saturation."""
    # Expected fraction of bits set to 1
    fill = 1 - (1 - 1 / m) ** (k * n)
    if fill > 0.95:
        print(
            f"\n⚠  Warning: with n={n}, m={m}, k={k} the filter will be "
            f"~{fill*100:.0f}% full — expect very high false positive rate.\n"
            f"   Consider increasing m (filter size) or decreasing n.\n"
            f"   Recommended m ≥ {int(math.ceil(-n * math.log(0.01) / math.log(2)**2))} "
            f"for ~1% FP rate.\n"
        )


# =====================================
# Main
# =====================================
def main():
    print("\nBloom Filter Lab\n")

    n = read_positive_int("Enter number of elements (n): ")
    m = read_positive_int("Enter filter size   (m): ")
    k = read_positive_int("Enter number of hash functions (k): ")

    warn_if_saturated(n, m, k)

    # ---------- fill ----------
    bf = BloomFilter(m, k)
    data = random.sample(range(1, 100_000), n)
    print(f"\nAdding {n} elements...\n")
    for x in data:
        bf.add(x)

    print(f"\nFilter fill ratio: {bf.fill_ratio:.2%}  "
          f"({sum(bf.bit_array)}/{m} bits set)")

    # ---------- membership test ----------
    print("\nTesting membership (10 random probes)...\n")
    for _ in range(10):
        x = random.randint(1, 100_000)
        bf.check(x)

    # ---------- false positive experiment ----------
    print("\nRunning false positive experiment (1 000 samples)...\n")
    fp_rate = false_positive_test(n, m, k)
    print(f"False positive rate: {fp_rate:.4f}  ({fp_rate*100:.2f}%)")

    # Theoretical expectation
    expected_fp = (1 - math.exp(-k * n / m)) ** k
    print(f"Theoretical FP rate: {expected_fp:.4f}  ({expected_fp*100:.2f}%)")

    # ---------- optimal k ----------
    best_k, best_fp = find_optimal_k(n, m)

    print(f"\nOptimal k found experimentally:")
    print(f"  k = {best_k},  false positive rate = {best_fp:.4f}")

    k_theoretical = (m / n) * math.log(2)
    print(f"Theoretical optimal k ≈ {k_theoretical:.2f}")


if __name__ == "__main__":
    main()