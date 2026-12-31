---
description: |
  [TOPIC] Python API
  [DETAILS] Public Python API of scitex-benchmark — exported functions, signatures,
  return types, and minimal usage examples per function.
tags: [scitex-benchmark-python-api]
---

# Python API

```python
import scitex_benchmark as sb
```

## Benchmark

### `benchmark_function(func, args=(), kwargs=None, iterations=10, warmup=2, input_size=None, measure_memory=False)`

Calls `func(*args, **kwargs)` repeatedly and returns a `BenchmarkResult` with
`function_name`, `module`, `mean_time`, `std_time`, `min_time`, `max_time` (seconds)
and `iterations`. With `measure_memory=True`, `memory_usage` is the memory of the
whole process in MB after the runs.

```python
import scitex_benchmark as sb

result = sb.benchmark_function(sum, args=(range(10**5),), iterations=5)
print(result.mean_time, result.min_time, result.std_time)
print(result.to_dict())
```

### `compare_implementations(implementations, test_data_generator, iterations=10, sizes=None)`

Runs each implementation on the same data. Returns a DataFrame with the columns
`implementation`, `mean_time`, `std_time` and `speedup` (relative to the first one).
With `sizes` the generator gets the size, and there is a column `size`.

```python
import scitex_benchmark as sb


def with_loop(values):
    total = 0
    for value in values:
        total += value
    return total


df = sb.compare_implementations(
    implementations={"loop": with_loop, "builtin": sum},
    test_data_generator=lambda size: ((list(range(size)),), {}),
    iterations=5,
    sizes=[1_000, 10_000],
)
print(df)
```

### `BenchmarkSuite(name)`

| Method | Description |
|---|---|
| `add_benchmark(func, test_data_generator, name=None, sizes=None)` | Register a benchmark |
| `run(iterations=10, verbose=True)` | Run all, return a DataFrame |
| `save_results(path)` | Save the last run as CSV |
| `compare_with_baseline(baseline_path)` | Compare the last run with such a CSV; column `speedup` |

```python
import scitex_benchmark as sb

suite = sb.BenchmarkSuite("sorting")
suite.add_benchmark(sorted, lambda size: ((list(range(size)),), {}), sizes=[100, 1_000])
suite.run(iterations=5, verbose=False)
suite.save_results("baseline.csv")

suite.run(iterations=5, verbose=False)
print(suite.compare_with_baseline("baseline.csv")[["size", "speedup"]])
```

- `benchmark_module(module_name, pattern="test_*")`: a suite of the matching
  functions of a module, which are called without arguments.
- `run_all_benchmarks(output_dir="./benchmark_results")`: runs the built-in suites
  for NumPy file loading (up to 100 MB) and SciPy Pearson correlation, writes CSV files and returns
  a dict of DataFrames.

## Profile

- `profile_function(func)`: a decorator that runs each call under `cProfile`.
- `get_profile_report()`: a dict, function name to `call_count`, `total_time`,
  `avg_time` and `profile` (the text of cProfile).
- `profile_module(module_name, pattern="*")`: replaces the matching functions **in
  the module** by profiled ones and returns a profiler; its `get_report()` has the
  results, `get_profile_report()` does not.
- `profile_block(name)` is not part of the top level: import it from
  `scitex_benchmark.profiler`. It prints the profile of a `with` block.

```python
import math

import scitex_benchmark as sb
from scitex_benchmark.profiler import profile_block


@sb.profile_function
def work(n):
    return sum(range(n))


work(10_000)
print(sb.get_profile_report()["work"]["call_count"])     # 1

profiler = sb.profile_module("math", pattern="sqrt")
math.sqrt(2)
print(profiler.get_report()["sqrt"]["call_count"])       # 1

with profile_block("sorting"):
    sorted(range(10_000))
```

## Monitor

- `track_performance(func)`: a decorator that records duration, memory change, sizes
  and errors of each call, but only after `start_monitoring()`, which is in
  `scitex_benchmark.monitor`, as are `stop_monitoring()` and
  `set_performance_alerts(slow_function=..., memory_spike=..., error_rate=...)`.
- `get_performance_stats(function=None)`: `count`, `avg_time`, `min_time`, `max_time`
  and `error_rate` for each function, or for the one that is named.

```python
import scitex_benchmark as sb
from scitex_benchmark.monitor import start_monitoring


@sb.track_performance
def work(n):
    return sum(range(n))


start_monitoring()
work(10_000)
print(sb.get_performance_stats("work")["count"])     # 1
```

`PerformanceMonitor(max_history=1000)` is a monitor of your own. It holds what you
record; it does not watch the process.

| Method | Description |
|---|---|
| `start()` / `stop()` | Begin / end recording |
| `record_metric(metric)` | Record a `scitex_benchmark.monitor.PerformanceMetric` |
| `get_stats(function=None)` | Statistics, as above |
| `save_metrics(path)` / `load_metrics(path)` | Write / read all metrics as JSON |
| `add_alert_callback(callback)` | Call `callback(alert)` for slow calls (over 1 s), memory (over 100 MB) and errors (over 10 %) |
