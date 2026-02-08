# Assignment 3: Understanding Algorithm Efficiency and Scalability

This repo has my code and write-up for Assignment 3. The two main topics are Randomized Quicksort and Hashing with Chaining.


## What's in here

```
├── quicksort_analysis.py            # sorting comparison + timing + plots
├── hash_chaining.py                 # hash table implementation + benchmarks + plots
├── test_algorithms.py               # 52 unit tests across both implementations
├── Assignment_Report.md             # full analysis write-up
├── README.md
└── results/                         # auto-generated when you run the scripts
    ├── quicksort_results.csv
    ├── quicksort_random.png
    ├── quicksort_sorted.png
    ├── quicksort_reverse_sorted.png
    ├── quicksort_repeated.png
    ├── quicksort_combined.png
    ├── hash_collisions.png
    ├── hash_time_vs_size.png
    ├── hash_chain_lengths.png
    ├── hash_load_factor_impact.png
    ├── hash_resizes.png
    └── hash_results_aggregated.csv
```


## Requirements

You need Python 3.8+ and matplotlib. If you don't have matplotlib:

```bash
pip install matplotlib
```


## How to run

Quicksort comparison:

```bash
python quicksort_analysis.py
```

This tests both randomized and deterministic quicksort (first-element pivot) on random, sorted, reverse-sorted, and repeated-element arrays at sizes from 100 to 10,000. It prints timing tables to the console and saves CSV data and PNG plots into the results/ folder.

One thing to note: deterministic quicksort will hit Python's recursion limit on large sorted or reverse-sorted arrays. I set the limit to 50,000 but it still isn't enough for the O(n)-deep recursion that happens in the worst case. The script catches that and prints RecursionError in the table, which honestly just proves the point of the experiment.

Hash table demo and benchmarks:

```bash
python hash_chaining.py
```

This walks through basic insert/search/delete operations, then runs two benchmark suites. The first one scales n from 100 to 5,000 with a fixed load factor of 0.75. The second one holds n at 1,000 and varies the max load factor from 0.5 to 3.0. All the numbers and plots get saved to results/.

Tests:

```bash
python test_algorithms.py
```

There are 52 tests total. 13 cover randomized quicksort (random data, sorted, reversed, duplicates, edge cases, consistency across runs). 9 cover deterministic quicksort on smaller inputs to stay under the recursion limit. The remaining 30 cover the hash table: correctness of insert/search/delete, upsert, string keys, resizing, collision tracking, chain lengths, and various edge cases like zero keys, negative keys, and high load factors.

pytest can also be used:

```bash
pip install pytest
python -m pytest test_algorithms.py -v
```


## Quick summary of results

Randomized quicksort ran in O(n log n) time on every input type I tried. At n=10,000, it finished sorted arrays in about 14 ms. Deterministic quicksort matched it on random input, but fell apart on sorted and reverse-sorted arrays. At n=10,000 on reverse-sorted input it took around 2,336 ms compared to 13 ms for randomized. That's roughly a 180x difference.

The hash table kept all operations close to O(1) as long as the load factor stayed below 0.75 through dynamic resizing. Pushing the load factor higher made the max chain lengths grow (from about 2 at α=0.5 up to about 4 at α=3.0), though search and delete times at n=1,000 were still pretty flat. I'd expect a more visible gap at much larger input sizes.

The full analysis with tables, plots, and theoretical discussion is in Assignment_Report.md.