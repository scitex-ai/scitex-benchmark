---
name: scitex-benchmark
description: |
  [WHAT] Benchmarking utilities for Python functions — repeated timing with mean and spread, comparison of implementations, benchmark suites over input sizes, cProfile decorators and a monitor of function calls.
  [WHEN] Comparing implementations or guarding against perf regressions in research code.
  [HOW] `import scitex_benchmark as sb`, then `sb.benchmark_function(func, args=(x,))` or `sb.compare_implementations(...)`.
primary_interface: python
interfaces:
  python: 3
  cli: 0
  mcp: 0
  skills: 2
  hook: 0
  http: 0
canonical-location: scitex-benchmark/src/scitex_benchmark/_skills/scitex-benchmark/SKILL.md
tags: [scitex-benchmark]
---

> **Interfaces:** Python ⭐⭐⭐ · CLI — · MCP — · Skills ⭐⭐ · Hook — · HTTP —

# scitex-benchmark

Performance benchmarking, profiling and monitoring of functions.

```python
import scitex_benchmark as sb

result = sb.benchmark_function(sorted, args=(list(range(1000)),), iterations=20)
print(result.mean_time, result.std_time)     # seconds


@sb.profile_function                         # cProfile for every call
def work(n):
    return sum(range(n))


work(10_000)
print(sb.get_profile_report()["work"]["total_time"])
```

`@track_performance` and `PerformanceMonitor` collect duration, memory change and
errors of calls; they do not sample CPU or GPU. There is no command line.

## Sub-skills

### Core (01–09)
- [01_installation.md](01_installation.md) — install + import sanity check
- [02_quick-start.md](02_quick-start.md) — 30-second tour
- [03_python-api.md](03_python-api.md) — Python API surface
