import random
import time
import sys
import os
import copy
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# python's default 1000 is too shallow for deterministic qs on sorted data
sys.setrecursionlimit(50000)

RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)


# ---- sorting ----

def randomized_quicksort(arr, low, high):
    if low < high:
        pivot_index = randomized_partition(arr, low, high)
        randomized_quicksort(arr, low, pivot_index - 1)
        randomized_quicksort(arr, pivot_index + 1, high)


def randomized_partition(arr, low, high):
    # using a random pivot here to avoid O(n^2) on sorted lists
    rand_idx = random.randint(low, high)
    arr[rand_idx], arr[high] = arr[high], arr[rand_idx]
    return partition(arr, low, high)


def deterministic_quicksort(arr, low, high):
    if low < high:
        pivot_index = deterministic_partition(arr, low, high)
        deterministic_quicksort(arr, low, pivot_index - 1)
        deterministic_quicksort(arr, pivot_index + 1, high)


def deterministic_partition(arr, low, high):
    # first element as pivot — move it to end so we can reuse partition()
    arr[low], arr[high] = arr[high], arr[low]
    return partition(arr, low, high)


def partition(arr, low, high):
    # lomuto scheme: everything <= pivot ends up on the left
    pivot = arr[high]
    i = low - 1
    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


# ---- timing helper ----

def time_sort(sort_func, arr):
    arr_copy = copy.deepcopy(arr)
    start = time.perf_counter()
    sort_func(arr_copy, 0, len(arr_copy) - 1)
    end = time.perf_counter()
    return (end - start) * 1000


# ---- input generators ----

def generate_random_array(n):
    return [random.randint(0, n * 10) for _ in range(n)]

def generate_sorted_array(n):
    return list(range(n))

def generate_reverse_sorted_array(n):
    return list(range(n, 0, -1))

def generate_repeated_elements_array(n):
    # few distinct values to stress the partitioning
    return [random.choice([1, 2, 3, 4, 5]) for _ in range(n)]


# ---- plotting ----

def generate_plots(all_results, sizes, dist_names):
    for dist_name in dist_names:
        subset = [r for r in all_results if r["distribution"] == dist_name]
        x = [r["size"] for r in subset]
        y_rand = [r["Randomized QS"] for r in subset]
        y_det = [r["Deterministic QS"] for r in subset]

        fig, ax = plt.subplots(figsize=(8, 5))

        ax.plot(x, y_rand, "o-", color="green", linewidth=2,
                markersize=6, label="Randomized Quicksort")

        valid_x = [xi for xi, yi in zip(x, y_det) if yi is not None]
        valid_y = [yi for yi in y_det if yi is not None]
        ax.plot(valid_x, valid_y, "s-", color="red", linewidth=2,
                markersize=6, label="Deterministic Quicksort")

        for xi, yi in zip(x, y_det):
            if yi is None:
                y_max = max(v for v in y_rand if v is not None)
                ax.annotate("RecursionError", xy=(xi, 0),
                            fontsize=8, color="red", ha="center",
                            arrowprops=dict(arrowstyle="->", color="red"),
                            xytext=(xi, y_max * 0.3))

        ax.set_title(f"Quicksort Comparison — {dist_name} Input", fontsize=13)
        ax.set_xlabel("Array Size (n)", fontsize=11)
        ax.set_ylabel("Average Time (ms)", fontsize=11)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        fig.tight_layout()

        safe_name = dist_name.lower().replace("-", "_").replace(" ", "_")
        fname = os.path.join(RESULTS_DIR, f"quicksort_{safe_name}.png")
        fig.savefig(fname, dpi=150)
        plt.close(fig)
        print(f"  Plot saved: {fname}")

    # combined 2x2 view
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Quicksort: Randomized vs Deterministic Across Distributions",
                 fontsize=14, fontweight="bold")

    for ax, dist_name in zip(axes.flat, dist_names):
        subset = [r for r in all_results if r["distribution"] == dist_name]
        x = [r["size"] for r in subset]
        y_rand = [r["Randomized QS"] for r in subset]
        y_det = [r["Deterministic QS"] for r in subset]

        ax.plot(x, y_rand, "o-", color="green", linewidth=2,
                markersize=5, label="Randomized")

        valid_x = [xi for xi, yi in zip(x, y_det) if yi is not None]
        valid_y = [yi for yi in y_det if yi is not None]
        ax.plot(valid_x, valid_y, "s-", color="red", linewidth=2,
                markersize=5, label="Deterministic")

        ax.set_title(dist_name, fontsize=12)
        ax.set_xlabel("n")
        ax.set_ylabel("Time (ms)")
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fname = os.path.join(RESULTS_DIR, "quicksort_combined.png")
    fig.savefig(fname, dpi=150)
    plt.close(fig)
    print(f"  Combined plot saved: {fname}")


# ---- main experiment ----

def run_experiment():
    sizes = [100, 500, 1000, 5000, 10000]
    num_trials = 3

    distributions = {
        "Random":          generate_random_array,
        "Sorted":          generate_sorted_array,
        "Reverse-Sorted":  generate_reverse_sorted_array,
        "Repeated":        generate_repeated_elements_array,
    }

    algorithms = {
        "Randomized QS":    randomized_quicksort,
        "Deterministic QS": deterministic_quicksort,
    }

    all_results = []

    print("=" * 80)
    print("Quicksort Comparison: Randomized vs Deterministic (first-element pivot)")
    print("=" * 80)
    print(f"Trials per configuration: {num_trials}\n")

    for dist_name, generator in distributions.items():
        print(f"\n--- Distribution: {dist_name} ---")
        print(f"{'Size':<10}", end="")
        for algo_name in algorithms:
            print(f"{algo_name + ' (ms)':<25}", end="")
        print()
        print("-" * 60)

        for n in sizes:
            row = f"{n:<10}"
            row_data = {"distribution": dist_name, "size": n}
            for algo_name, algo_func in algorithms.items():
                times = []
                for _ in range(num_trials):
                    arr = generator(n)
                    try:
                        t = time_sort(algo_func, arr)
                        times.append(t)
                    except RecursionError:
                        times.append(float('inf'))
                avg_time = sum(times) / len(times)
                if avg_time == float('inf'):
                    row += f"{'RecursionError':<25}"
                    row_data[algo_name] = None
                else:
                    row += f"{avg_time:<25.4f}"
                    row_data[algo_name] = round(avg_time, 4)
            all_results.append(row_data)
            print(row)

    print("\n" + "=" * 80)
    print("Experiment complete.")
    print("=" * 80)

    # quick sanity check
    print("\nSanity check (randomized quicksort on a small array):")
    test = [9, 3, 7, 1, 5, 8, 2, 6, 4, 0]
    print(f"  Before: {test}")
    randomized_quicksort(test, 0, len(test) - 1)
    print(f"  After:  {test}")

    print("\nEdge cases:")
    empty = []
    randomized_quicksort(empty, 0, len(empty) - 1)
    print(f"  Empty array: {empty}")

    single = [42]
    randomized_quicksort(single, 0, 0)
    print(f"  Single element: {single}")

    dupes = [5, 5, 5, 5, 5]
    randomized_quicksort(dupes, 0, len(dupes) - 1)
    print(f"  All duplicates: {dupes}")

    csv_path = os.path.join(RESULTS_DIR, "quicksort_results.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["distribution", "size",
                                                "Randomized QS", "Deterministic QS"])
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nCSV saved to {csv_path}")

    print("\nGenerating plots...")
    generate_plots(all_results, sizes, list(distributions.keys()))
    print("All plots saved to results/ folder.")


if __name__ == "__main__":
    run_experiment()