# scitex-benchmark

<p align="center">
  <a href="https://scitex.ai">
    <img src="docs/scitex-icon-navy-inverted.png" alt="SciTeX" width="80">
  </a>
</p>

<p align="center"><b>Performance benchmarking, runtime monitoring, and profiling helpers.</b></p>

<p align="center">
  <a href="https://scitex-benchmark.readthedocs.io/">Full Documentation</a> · <code>uv pip install scitex-benchmark[all]</code>
</p>

<!-- scitex-badges:start -->
<p align="center">
  <a href="https://pypi.org/project/scitex-benchmark/"><img src="https://img.shields.io/pypi/v/scitex-benchmark?label=pypi" alt="pypi"></a>
  <a href="https://pypi.org/project/scitex-benchmark/"><img src="https://img.shields.io/pypi/pyversions/scitex-benchmark?label=python" alt="python"></a>
  <a href="https://scitex-benchmark.readthedocs.io/en/latest/"><img src="https://img.shields.io/readthedocs/scitex-benchmark?label=docs" alt="docs"></a>
</p>
<p align="center">
  <a href="https://github.com/ywatanabe1989/scitex-benchmark/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/ywatanabe1989/scitex-benchmark/ci.yml?branch=develop&label=tests" alt="tests"></a>
  <a href="https://codecov.io/gh/ywatanabe1989/scitex-benchmark"><img src="https://img.shields.io/codecov/c/github/ywatanabe1989/scitex-benchmark/develop?label=cov" alt="cov"></a>
</p>
<!-- scitex-badges:end -->

---

## Quick Start

```python
import scitex_benchmark as sb

my_input = list(range(10_000))

# Single-function benchmark
result = sb.benchmark_function(
    sorted,
    args=(my_input,),
    iterations=20,
    warmup=2,
)
print(f"{result.function_name}: {result.mean_time:.3f}s ± {result.std_time:.3f}s")

# Compare two implementations
df = sb.compare_implementations(
    implementations={"v1": sorted, "v2": list},
    test_data_generator=lambda: ((my_input,), {}),
)
print(df)
```

## Demo

```mermaid
flowchart LR
    Code[user code] --> P[profile_function]
    Code --> B[benchmark - repeated runs]
    Code --> M[track_performance - every call]
    P --> Stats[time + memory]
    B --> Stats
    M --> Stats
    Stats --> Report[summary - DataFrame / CSV]
```

<p align="center"><sub><b>Figure 1.</b> Demo. Profile, benchmark, or monitor any callable; results land in DataFrames/CSVs.</sub></p>

## Installation

```bash
uv pip install "scitex-benchmark[all]"
```

<details>
<summary><strong>Extras</strong></summary>

| Extra | Enables |
|-------|---------|
| `all` | Everything below (`dev` + `docs`) |
| `dev` | Test/lint tools (`pytest`, `ruff`, `scitex-dev`) |
| `docs` | Sphinx build (`sphinx`, theme/parser extensions) |

</details>

## Architecture

```mermaid
flowchart LR
    FN[callable] --> BP[benchmark_function]
    BP --> DF[results DataFrame]
    SUITE[BenchmarkSuite] --> BP
    DF --> CSV[CSV on disk]
    PROF[profile_function] --> CP[cProfile stats]
    MON[PerformanceMonitor] --> RSS[time / memory / errors of calls]
```

<p align="center"><sub><b>Figure 2.</b> Architecture. Callables flow into benchmark runs, profilers, or monitors; outputs are DataFrames, CSVs, or stat reports.</sub></p>

## 1 Interfaces

<details open>
<summary><strong>Python API</strong></summary>

<br>

```python
import scitex_benchmark as sb

# Benchmark suite — repeated runs collected in one table
suite = sb.BenchmarkSuite("sorting")
suite.add_benchmark(sorted, lambda: ((list(range(1_000)),), {}), "1,000 values")
suite.add_benchmark(sorted, lambda: ((list(range(10_000)),), {}), "10,000 values")
results = suite.run()

# Performance monitor — time, memory change and errors of each call
from scitex_benchmark.monitor import start_monitoring

@sb.track_performance
def job(n):
    return sum(range(n))

start_monitoring()
job(10_000)
stats = sb.get_performance_stats()

# Profiler decorator — cProfile instrumentation
@sb.profile_function
def hot_function(x):
    return x ** 2
```

</details>

## Status

Standalone fork of `scitex.benchmark`. Core deps are `pandas` / `numpy` /
`psutil` / `scitex-io` / `scitex-stats` / `scitex-logging`. The umbrella
package's `scitex.benchmark` import path is preserved via a `sys.modules`-alias
bridge. The `scitex-io` / `scitex-stats` convenience builders are core
dependencies, so every suite constructor works out of the box.

## Part of SciTeX

`scitex-benchmark` is part of [**SciTeX**](https://scitex.ai). Install via
the umbrella with `pip install scitex[benchmark]` to use as
`scitex.benchmark` (Python) or `scitex benchmark ...` (CLI).

>Four Freedoms for Research
>
>0. The freedom to **run** your research anywhere — your machine, your terms.
>1. The freedom to **study** how every step works — from raw data to final manuscript.
>2. The freedom to **redistribute** your workflows, not just your papers.
>3. The freedom to **modify** any module and share improvements with the community.
>
>AGPL-3.0 — because we believe research infrastructure deserves the same freedoms as the software it runs on.

## License

AGPL-3.0-only (see [LICENSE](./LICENSE)).

---

<p align="center">
  <a href="https://scitex.ai" target="_blank"><img src="docs/scitex-icon-navy-inverted.png" alt="SciTeX" width="40"/></a>
</p>
