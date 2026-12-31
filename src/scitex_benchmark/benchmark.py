#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Time-stamp: "2025-07-25 05:30:00"
# File: benchmark.py

"""
Core benchmarking functionality for SciTeX.
"""

import copy
import gc
import inspect
import os
import time
from contextlib import AbstractContextManager, contextmanager, nullcontext
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import scitex_logging as slogging

log = slogging.getLogger(__name__)
# These explicit report APIs render user-requested text on stdout. Keep
# diagnostics on log, and preserve report output regardless of its threshold.
console = slogging.getPlainConsole(__name__)


@dataclass
class BenchmarkResult:
    """Results from a benchmark run."""

    function_name: str
    module: str
    mean_time: float
    std_time: float
    min_time: float
    max_time: float
    iterations: int
    input_size: Optional[str] = None
    memory_usage: Optional[float] = None
    notes: Optional[str] = None

    def __str__(self):
        return (
            f"{self.function_name}: {self.mean_time:.3f}s ± {self.std_time:.3f}s "
            f"(n={self.iterations})"
        )

    def to_dict(self):
        """Convert to dictionary for easy serialization."""
        return {
            "function": self.function_name,
            "module": self.module,
            "mean_time": self.mean_time,
            "std_time": self.std_time,
            "min_time": self.min_time,
            "max_time": self.max_time,
            "iterations": self.iterations,
            "input_size": self.input_size,
            "memory_usage": self.memory_usage,
            "notes": self.notes,
        }


def benchmark_function(
    func: Callable,
    args: tuple = (),
    kwargs: dict = None,
    iterations: int = 10,
    warmup: int = 2,
    input_size: Optional[str] = None,
    measure_memory: bool = False,
) -> BenchmarkResult:
    """
    Benchmark a single function.

    Parameters
    ----------
    func : Callable
        Function to benchmark
    args : tuple
        Arguments to pass to function
    kwargs : dict
        Keyword arguments to pass to function
    iterations : int
        Number of benchmark iterations
    warmup : int
        Number of warmup iterations
    input_size : str, optional
        Description of input size
    measure_memory : bool
        Whether to measure memory usage

    Returns
    -------
    BenchmarkResult
        Benchmark results
    """
    if kwargs is None:
        kwargs = {}

    # Warmup runs
    for _ in range(warmup):
        _ = func(*args, **kwargs)

    # Garbage collection before timing
    gc.collect()

    # Timing runs
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        _ = func(*args, **kwargs)
        end = time.perf_counter()
        times.append(end - start)

    times = np.array(times)

    # Get function info
    module = inspect.getmodule(func).__name__ if inspect.getmodule(func) else "unknown"

    # Memory measurement (simplified)
    memory_usage = None
    if measure_memory:
        try:
            import psutil

            process = psutil.Process(os.getpid())
            memory_usage = process.memory_info().rss / 1024 / 1024  # MB
        except Exception:
            pass

    return BenchmarkResult(
        function_name=func.__name__,
        module=module,
        mean_time=np.mean(times),
        std_time=np.std(times),
        min_time=np.min(times),
        max_time=np.max(times),
        iterations=iterations,
        input_size=input_size,
        memory_usage=memory_usage,
    )


def _size_parameter(test_data_generator: Callable) -> Optional[inspect.Parameter]:
    """Find a parameter that accepts a benchmark size."""
    try:
        parameters = inspect.signature(test_data_generator).parameters.values()
    except (TypeError, ValueError):
        return None
    return next(
        (
            p
            for p in parameters
            if (
                p.name == "size"
                and p.kind
                in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)
            )
            or (
                p.default is p.empty
                and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)
            )
        ),
        None,
    )


def _check_sizes(test_data_generator: Callable, sizes) -> None:
    if sizes and len(sizes) > 1 and _size_parameter(test_data_generator) is None:
        raise ValueError(
            f"sizes {list(sizes)} would all measure the same data: the test data "
            "generator takes no argument. Give it one, for example "
            "lambda size: ((make_data(size),), {})"
        )


def _data_of(test_data_generator: Callable, size):
    parameter = _size_parameter(test_data_generator) if size is not None else None
    if parameter is not None:
        if parameter.kind != parameter.POSITIONAL_ONLY and parameter.name == "size":
            return test_data_generator(size=size)
        return test_data_generator(size)
    return test_data_generator()


def compare_implementations(
    implementations: Dict[str, Callable],
    test_data_generator: Callable[..., Tuple[tuple, dict]],
    iterations: int = 10,
    sizes: Optional[List[str]] = None,
) -> pd.DataFrame:
    """
    Compare multiple implementations of the same functionality.

    Parameters
    ----------
    implementations : dict
        Dictionary mapping implementation names to functions
    test_data_generator : callable
        Function that returns (args, kwargs) for testing. With ``sizes`` it takes
        the size as its argument. The generated inputs must support deep copying.
    iterations : int
        Number of iterations per implementation
    sizes : list, optional
        Input sizes to test; the result then has a ``size`` column and each
        speedup is relative to the first implementation at the same size

    Returns
    -------
    pd.DataFrame
        Comparison results
    """
    _check_sizes(test_data_generator, sizes)
    results = []
    for size in sizes or [None]:
        # The same data for all of them, and a fresh copy for each, because an
        # implementation may change its input.
        data = _data_of(test_data_generator, size)
        for name, func in implementations.items():
            args, kwargs = copy.deepcopy(data) if len(implementations) > 1 else data
            result = benchmark_function(
                func, args=args, kwargs=kwargs, iterations=iterations
            )
            row = {
                "implementation": name,
                "mean_time": result.mean_time,
                "std_time": result.std_time,
            }
            results.append(row if size is None else {"size": size, **row})

    df = pd.DataFrame(results)

    # Speedup relative to the first implementation, within each size
    if sizes:
        baseline = df.groupby("size", sort=False)["mean_time"].transform("first")
    else:
        baseline = df.iloc[0]["mean_time"]
    df["speedup"] = baseline / df["mean_time"]
    return df


class BenchmarkSuite:
    """Collection of benchmarks for a module or set of functions."""

    def __init__(self, name: str):
        self.name = name
        self.benchmarks = []
        self.results = []

    def add_benchmark(
        self,
        func: Callable,
        test_data_generator: Callable[
            ..., Tuple[tuple, dict] | AbstractContextManager[Tuple[tuple, dict]]
        ],
        name: Optional[str] = None,
        sizes: Optional[List[str]] = None,
    ):
        """Add a benchmark using a generator of (args, kwargs).

        A size-aware generator receives the requested size. It can return a
        context manager that keeps temporary inputs alive during timing.
        """
        _check_sizes(test_data_generator, sizes)
        self.benchmarks.append(
            {
                "func": func,
                "data_gen": test_data_generator,
                "name": name or func.__name__,
                "sizes": sizes or ["default"],
                "has_explicit_sizes": bool(sizes),
            }
        )

    def run(self, iterations: int = 10, verbose: bool = True) -> pd.DataFrame:
        """Run all benchmarks in the suite."""
        results = []

        for benchmark in self.benchmarks:
            if verbose:
                console.emit(f"Running benchmark: {benchmark['name']}")

            for size in benchmark["sizes"]:
                # Generate test data
                data = _data_of(
                    benchmark["data_gen"],
                    size if benchmark.get("has_explicit_sizes") else None,
                )
                inputs = (
                    data
                    if isinstance(data, AbstractContextManager)
                    else nullcontext(data)
                )
                with inputs as (args, kwargs):
                    result = benchmark_function(
                        benchmark["func"],
                        args=args,
                        kwargs=kwargs,
                        iterations=iterations,
                        input_size=size,
                    )

                result_dict = result.to_dict()
                result_dict["size"] = size
                results.append(result_dict)

                if verbose:
                    console.emit(f"  {size}: {result}")

        self.results = pd.DataFrame(results)
        return self.results

    def save_results(self, path: str):
        """Save benchmark results to CSV."""
        if self.results is not None:
            self.results.to_csv(path, index=False)

    def compare_with_baseline(self, baseline_path: str) -> pd.DataFrame:
        """Compare current results with baseline."""
        baseline = pd.read_csv(baseline_path)

        # Merge on function name and size
        comparison = pd.merge(
            self.results,
            baseline,
            on=["function", "size"],
            suffixes=("_current", "_baseline"),
        )

        # Calculate speedup
        comparison["speedup"] = (
            comparison["mean_time_baseline"] / comparison["mean_time_current"]
        )

        return comparison


def benchmark_module(module_name: str, pattern: str = "test_*") -> BenchmarkSuite:
    """
    Create a benchmark suite for all matching functions in a module.

    Parameters
    ----------
    module_name : str
        Name of module to benchmark
    pattern : str
        Pattern to match function names

    Returns
    -------
    BenchmarkSuite
        Suite containing all matching benchmarks
    """
    import fnmatch
    import importlib

    module = importlib.import_module(module_name)
    suite = BenchmarkSuite(module_name)

    # Find all matching functions
    for name in dir(module):
        if fnmatch.fnmatch(name, pattern):
            func = getattr(module, name)
            if callable(func):
                # Create simple test data generator
                def data_gen():
                    return (), {}

                suite.add_benchmark(func, data_gen, name)

    return suite


# Pre-defined benchmark suites for common SciTeX modules
def create_io_benchmark_suite() -> BenchmarkSuite:
    """Create benchmark suite for I/O operations."""
    import tempfile

    import numpy as np

    suite = BenchmarkSuite("IO Operations")

    # Benchmark numpy file loading
    @contextmanager
    def numpy_data_gen(size):
        n = int(size.removesuffix("MB")) * 1_000_000 // 8  # float64
        data = np.random.default_rng(0).standard_normal(n)
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "data.npy"
            np.save(path, data)
            yield (str(path),), {}

    suite.add_benchmark(
        np.load, numpy_data_gen, "load_numpy", sizes=["1MB", "10MB", "100MB"]
    )

    return suite


def create_stats_benchmark_suite() -> BenchmarkSuite:
    """Create benchmark suite for statistics operations."""
    import numpy as np
    from scipy.stats import pearsonr

    suite = BenchmarkSuite("Statistics Operations")

    # Benchmark correlation
    def corr_data_gen(size):
        n = int(size.removesuffix("_samples"))
        rng = np.random.default_rng(0)
        x = rng.standard_normal(n)
        y = x + rng.standard_normal(n) * 0.5
        return (x, y), {}

    suite.add_benchmark(
        pearsonr,
        corr_data_gen,
        "correlation_test",
        sizes=["1000_samples", "10000_samples"],
    )

    return suite


def run_all_benchmarks(
    output_dir: str = "./benchmark_results",
) -> Dict[str, pd.DataFrame]:
    """
    Run all pre-defined benchmark suites.

    Parameters
    ----------
    output_dir : str
        Directory to save results

    Returns
    -------
    dict
        Dictionary mapping suite names to results
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    suites = {
        "io": create_io_benchmark_suite(),
        "stats": create_stats_benchmark_suite(),
    }

    results = {}
    for name, suite in suites.items():
        console.emit(f"\nRunning {name} benchmarks...")
        df = suite.run()

        # Save results
        suite.save_results(output_path / f"{name}_benchmark.csv")
        results[name] = df

    # Create summary
    summary = []
    for name, df in results.items():
        summary.append(
            {
                "suite": name,
                "functions": len(df["function"].unique()),
                "mean_time": df["mean_time"].mean(),
                "total_time": df["mean_time"].sum(),
            }
        )

    summary_df = pd.DataFrame(summary)
    summary_df.to_csv(output_path / "benchmark_summary.csv", index=False)

    console.emit(f"\nBenchmark results saved to {output_path}")
    return results
