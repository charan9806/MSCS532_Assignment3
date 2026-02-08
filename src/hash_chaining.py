import random
import time
import os
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)


class HashNode:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


class HashTableChaining:

    _PRIME = 109345121

    def __init__(self, initial_capacity=16, max_load_factor=0.75):
        self._capacity = initial_capacity
        self._max_load_factor = max_load_factor
        self._size = 0
        self._table = [None] * self._capacity
        self._collisions = 0
        self._resize_count = 0

        # coefficients for universal hash — picked once per table lifetime
        self._a = random.randint(1, self._PRIME - 1)
        self._b = random.randint(0, self._PRIME - 1)

    def _hash(self, key):
        # h(k) = ((a*k + b) mod p) mod m
        k = hash(key) if not isinstance(key, int) else key
        return ((self._a * k + self._b) % self._PRIME) % self._capacity

    def insert(self, key, value):
        idx = self._hash(key)
        node = self._table[idx]

        # check if key already exists — update if so
        while node is not None:
            if node.key == key:
                node.value = value
                return
            node = node.next

        if self._table[idx] is not None:
            self._collisions += 1

        # prepend new node to the chain
        new_node = HashNode(key, value)
        new_node.next = self._table[idx]
        self._table[idx] = new_node
        self._size += 1

        if self.load_factor() > self._max_load_factor:
            self._resize(self._capacity * 2)

    def search(self, key):
        idx = self._hash(key)
        node = self._table[idx]
        while node is not None:
            if node.key == key:
                return node.value
            node = node.next
        return None

    def delete(self, key):
        idx = self._hash(key)
        node = self._table[idx]
        prev = None

        while node is not None:
            if node.key == key:
                if prev is None:
                    self._table[idx] = node.next
                else:
                    prev.next = node.next
                self._size -= 1
                return True
            prev = node
            node = node.next
        return False

    def load_factor(self):
        return self._size / self._capacity

    def _resize(self, new_capacity):
        old_table = self._table
        self._capacity = new_capacity
        self._table = [None] * self._capacity
        self._size = 0

        # new coefficients since table size changed
        self._a = random.randint(1, self._PRIME - 1)
        self._b = random.randint(0, self._PRIME - 1)

        self._resize_count += 1

        for head in old_table:
            node = head
            while node is not None:
                self.insert(node.key, node.value)
                node = node.next

    def get_chain_lengths(self):
        lengths = []
        for head in self._table:
            length = 0
            node = head
            while node is not None:
                length += 1
                node = node.next
            lengths.append(length)
        return lengths

    def __len__(self):
        return self._size

    def __contains__(self, key):
        return self.search(key) is not None

    def display_stats(self):
        chain_lengths = self.get_chain_lengths()
        non_empty = [l for l in chain_lengths if l > 0]
        print(f"  Capacity:        {self._capacity}")
        print(f"  Size (elements): {self._size}")
        print(f"  Load factor:     {self.load_factor():.3f}")
        print(f"  Collisions:      {self._collisions}")
        print(f"  Resizes:         {self._resize_count}")
        print(f"  Non-empty slots: {len(non_empty)}")
        if non_empty:
            print(f"  Max chain len:   {max(chain_lengths)}")
            print(f"  Avg chain len:   {sum(non_empty)/len(non_empty):.2f}")
        else:
            print("  Table is empty.")


# ---- benchmarks ----

def benchmark_size_scaling(sizes, num_trials=3, max_load_factor=0.75):
    results = []
    for n in sizes:
        insert_times, search_times, delete_times = [], [], []
        collision_counts = []

        for _ in range(num_trials):
            ht = HashTableChaining(initial_capacity=16,
                                   max_load_factor=max_load_factor)
            keys = list(range(n))
            random.shuffle(keys)

            start = time.perf_counter()
            for k in keys:
                ht.insert(k, f"val_{k}")
            insert_times.append(time.perf_counter() - start)
            collision_counts.append(ht._collisions)

            random.shuffle(keys)
            start = time.perf_counter()
            for k in keys:
                ht.search(k)
            search_times.append(time.perf_counter() - start)

            delete_keys = keys[:n // 2]
            start = time.perf_counter()
            for k in delete_keys:
                ht.delete(k)
            delete_times.append(time.perf_counter() - start)

        chain_lengths = ht.get_chain_lengths()
        non_empty = [l for l in chain_lengths if l > 0]

        results.append({
            "n": n,
            "avg_insert": sum(insert_times) / num_trials,
            "avg_search": sum(search_times) / num_trials,
            "avg_delete": sum(delete_times) / num_trials,
            "avg_collisions": sum(collision_counts) / num_trials,
            "final_load": ht.load_factor(),
            "max_chain": max(chain_lengths) if chain_lengths else 0,
            "avg_chain": sum(non_empty) / len(non_empty) if non_empty else 0,
            "capacity": ht._capacity,
            "resizes": ht._resize_count,
        })
    return results


def benchmark_load_factor_impact(n=1000, num_trials=3):
    load_factors = [0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
    results = []

    for lf in load_factors:
        insert_times, search_times, delete_times = [], [], []
        collision_counts, resize_counts = [], []
        max_chains, avg_chains = [], []

        for _ in range(num_trials):
            ht = HashTableChaining(initial_capacity=16, max_load_factor=lf)
            keys = list(range(n))
            random.shuffle(keys)

            start = time.perf_counter()
            for k in keys:
                ht.insert(k, f"val_{k}")
            insert_times.append(time.perf_counter() - start)
            collision_counts.append(ht._collisions)
            resize_counts.append(ht._resize_count)

            chain_lengths = ht.get_chain_lengths()
            non_empty = [l for l in chain_lengths if l > 0]
            max_chains.append(max(chain_lengths) if chain_lengths else 0)
            avg_chains.append(sum(non_empty) / len(non_empty) if non_empty else 0)

            random.shuffle(keys)
            start = time.perf_counter()
            for k in keys:
                ht.search(k)
            search_times.append(time.perf_counter() - start)

            delete_keys = keys[:n // 2]
            start = time.perf_counter()
            for k in delete_keys:
                ht.delete(k)
            delete_times.append(time.perf_counter() - start)

        results.append({
            "load_factor": lf,
            "avg_insert": sum(insert_times) / num_trials,
            "avg_search": sum(search_times) / num_trials,
            "avg_delete": sum(delete_times) / num_trials,
            "avg_collisions": sum(collision_counts) / num_trials,
            "avg_resizes": sum(resize_counts) / num_trials,
            "avg_max_chain": sum(max_chains) / num_trials,
            "avg_avg_chain": sum(avg_chains) / num_trials,
            "capacity": ht._capacity,
        })
    return results


# ---- plot generation ----

def plot_collisions_vs_size(size_results):
    fig, ax = plt.subplots(figsize=(8, 5))
    x = [r["n"] for r in size_results]
    y = [r["avg_collisions"] for r in size_results]
    ax.plot(x, y, "o-", color="red", linewidth=2, markersize=6)
    ax.set_title("Hash Table: Collisions vs Input Size", fontsize=13)
    ax.set_xlabel("Number of Elements (n)", fontsize=11)
    ax.set_ylabel("Average Number of Collisions", fontsize=11)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(RESULTS_DIR, "hash_collisions.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved: {path}")


def plot_time_vs_size(size_results):
    fig, ax = plt.subplots(figsize=(8, 5))
    x = [r["n"] for r in size_results]
    ax.plot(x, [r["avg_insert"] for r in size_results],
            "o-", color="steelblue", linewidth=2, markersize=6, label="Insert")
    ax.plot(x, [r["avg_search"] for r in size_results],
            "o-", color="orange", linewidth=2, markersize=6, label="Search")
    ax.plot(x, [r["avg_delete"] for r in size_results],
            "o-", color="green", linewidth=2, markersize=6, label="Delete")
    ax.set_title("Hash Table Operations: Time vs Input Size", fontsize=13)
    ax.set_xlabel("Number of Elements (n)", fontsize=11)
    ax.set_ylabel("Average Time (seconds)", fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(RESULTS_DIR, "hash_time_vs_size.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved: {path}")


def plot_chain_lengths_vs_load_factor(lf_results):
    fig, ax = plt.subplots(figsize=(8, 5))
    x = [r["load_factor"] for r in lf_results]
    ax.plot(x, [r["avg_avg_chain"] for r in lf_results],
            "o-", color="green", linewidth=2, markersize=6, label="Average Chain Length")
    ax.plot(x, [r["avg_max_chain"] for r in lf_results],
            "s-", color="red", linewidth=2, markersize=6, label="Max Chain Length")
    ax.set_title("Hash Table: Chain Length vs Load Factor (n=1000)", fontsize=13)
    ax.set_xlabel("Max Load Factor (α)", fontsize=11)
    ax.set_ylabel("Chain Length", fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(RESULTS_DIR, "hash_chain_lengths.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved: {path}")


def plot_time_vs_load_factor(lf_results):
    fig, ax = plt.subplots(figsize=(8, 5))
    x = [r["load_factor"] for r in lf_results]
    ax.plot(x, [r["avg_insert"] for r in lf_results],
            "o-", color="steelblue", linewidth=2, markersize=6, label="Insert")
    ax.plot(x, [r["avg_search"] for r in lf_results],
            "o-", color="orange", linewidth=2, markersize=6, label="Search")
    ax.plot(x, [r["avg_delete"] for r in lf_results],
            "o-", color="green", linewidth=2, markersize=6, label="Delete")
    ax.set_title("Hash Table Operations: Time vs Load Factor (n=1000)", fontsize=13)
    ax.set_xlabel("Max Load Factor (α)", fontsize=11)
    ax.set_ylabel("Average Time (seconds)", fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(RESULTS_DIR, "hash_load_factor_impact.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved: {path}")


def plot_resizes_vs_load_factor(lf_results):
    fig, ax = plt.subplots(figsize=(8, 5))
    x = [r["load_factor"] for r in lf_results]
    y = [r["avg_resizes"] for r in lf_results]
    ax.plot(x, y, "o-", color="purple", linewidth=2, markersize=6)
    ax.set_title("Hash Table: Resizes vs Load Factor (n=1000)", fontsize=13)
    ax.set_xlabel("Max Load Factor (α)", fontsize=11)
    ax.set_ylabel("Number of Resizes", fontsize=11)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    path = os.path.join(RESULTS_DIR, "hash_resizes.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Saved: {path}")


def save_aggregated_csv(size_results, lf_results):
    csv_path = os.path.join(RESULTS_DIR, "hash_results_aggregated.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["test", "operation", "n", "max_load_factor",
                         "initial_capacity", "avg_time_sec", "collisions",
                         "load_factor", "capacity", "resizes",
                         "max_chain", "avg_chain"])

        for r in size_results:
            for op in ["insert", "search", "delete"]:
                writer.writerow([
                    "size_scaling", op, r["n"], 0.75, 16,
                    r[f"avg_{op}"], r["avg_collisions"],
                    r["final_load"], r["capacity"], r["resizes"],
                    r["max_chain"], round(r["avg_chain"], 2),
                ])

        for r in lf_results:
            for op in ["insert", "search", "delete"]:
                writer.writerow([
                    "load_factor_impact", op, 1000, r["load_factor"], 16,
                    r[f"avg_{op}"], r["avg_collisions"],
                    r["load_factor"], r["capacity"], r["avg_resizes"],
                    r["avg_max_chain"], round(r["avg_avg_chain"], 2),
                ])

    print(f"\n  Aggregated CSV saved to {csv_path}")


# ---- demo + main ----

def run_demo():
    print("=" * 60)
    print("Hash Table with Chaining — Demo & Benchmarks")
    print("=" * 60)

    ht = HashTableChaining(initial_capacity=8)

    print("\n1) Inserting key-value pairs...")
    test_data = [
        (10, "apple"), (22, "banana"), (31, "cherry"),
        (4, "date"), (15, "elderberry"), (28, "fig"),
        (17, "grape"), (88, "honeydew"), (12, "kiwi"),
    ]
    for k, v in test_data:
        ht.insert(k, v)
    ht.display_stats()

    print("\n2) Searching for keys...")
    for key in [10, 31, 99]:
        result = ht.search(key)
        status = f"'{result}'" if result else "NOT FOUND"
        print(f"  search({key}) -> {status}")

    print("\n3) Deleting key 22...")
    ht.delete(22)
    print(f"  search(22) after delete -> {ht.search(22)}")

    print("\n4) Updating key 10's value...")
    ht.insert(10, "avocado")
    print(f"  search(10) -> '{ht.search(10)}'")

    print("\n5) String keys...")
    ht_str = HashTableChaining()
    words = ["hello", "world", "hash", "table", "chaining", "python", "algorithm"]
    for i, w in enumerate(words):
        ht_str.insert(w, i)
    for w in ["hash", "missing", "python"]:
        res = ht_str.search(w)
        print(f"  search('{w}') -> {res}")

    # benchmark 1: scaling with n
    print("\n" + "=" * 60)
    print("Benchmark 1: Size Scaling (load factor fixed at 0.75)")
    print("=" * 60)

    test_sizes = [100, 500, 1000, 2000, 5000]
    size_results = benchmark_size_scaling(test_sizes)

    for r in size_results:
        print(f"\n  n = {r['n']}")
        print(f"    Insert:     {r['avg_insert']*1000:.2f} ms")
        print(f"    Search:     {r['avg_search']*1000:.2f} ms")
        print(f"    Delete:     {r['avg_delete']*1000:.2f} ms")
        print(f"    Collisions: {r['avg_collisions']:.0f}")
        print(f"    Resizes:    {r['resizes']}")
        print(f"    Max chain:  {r['max_chain']}, Avg chain: {r['avg_chain']:.2f}")

    # benchmark 2: varying load factor threshold
    print("\n" + "=" * 60)
    print("Benchmark 2: Load Factor Impact (n fixed at 1000)")
    print("=" * 60)

    lf_results = benchmark_load_factor_impact(n=1000)

    for r in lf_results:
        print(f"\n  α = {r['load_factor']}")
        print(f"    Insert:     {r['avg_insert']*1000:.2f} ms")
        print(f"    Search:     {r['avg_search']*1000:.2f} ms")
        print(f"    Delete:     {r['avg_delete']*1000:.2f} ms")
        print(f"    Resizes:    {r['avg_resizes']:.0f}")
        print(f"    Max chain:  {r['avg_max_chain']:.1f}, Avg chain: {r['avg_avg_chain']:.2f}")

    print("\n" + "=" * 60)
    print("Generating Plots...")
    print("=" * 60)

    plot_collisions_vs_size(size_results)
    plot_time_vs_size(size_results)
    plot_chain_lengths_vs_load_factor(lf_results)
    plot_time_vs_load_factor(lf_results)
    plot_resizes_vs_load_factor(lf_results)
    save_aggregated_csv(size_results, lf_results)

    print("\nAll hash table plots and data saved to results/ folder.")


if __name__ == "__main__":
    run_demo()