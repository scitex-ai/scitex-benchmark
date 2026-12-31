#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Time-stamp: "2025-07-25 05:35:00"
# File: profiler.py

"""
Profiling tools for SciTeX performance analysis.
"""

import cProfile
import io
import pstats
import time
from contextlib import contextmanager
from functools import wraps
from typing import Any, Callable, Dict, Optional

import scitex_logging as slogging

log = slogging.getLogger(__name__)
# These explicit report APIs render user-requested text on stdout. Keep
# diagnostics on log, and preserve report output regardless of its threshold.
console = slogging.getPlainConsole(__name__)


class FunctionProfiler:
    """Profile individual function calls."""

    def __init__(self):
        self.profiles = {}
        self.call_counts = {}
        self.total_times = {}

    def profile(self, func: Callable) -> Callable:
        """
        Decorator to profile a function.

        Example
        -------
        >>> profiler = FunctionProfiler()
        >>> @profiler.profile
        ... def my_function(x):
        ...     return x ** 2
        """

        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create profiler for this call
            pr = cProfile.Profile()
            pr.enable()

            # Call function; stop profiling also when it fails, or nothing can be
            # profiled any more in this process
            start_time = time.perf_counter()
            try:
                result = func(*args, **kwargs)
            finally:
                pr.disable()
            end_time = time.perf_counter()

            # Store results
            func_name = func.__name__
            if func_name not in self.profiles:
                self.profiles[func_name] = []
                self.call_counts[func_name] = 0
                self.total_times[func_name] = 0.0

            self.profiles[func_name].append(pr)
            self.call_counts[func_name] += 1
            self.total_times[func_name] += end_time - start_time

            return result

        return wrapper

    def get_stats(self, func_name: str) -> Optional[pstats.Stats]:
        """Get profiling statistics for a function."""
        if func_name not in self.profiles:
            return None

        # Combine all profiles for this function
        combined = pstats.Stats(self.profiles[func_name][0])
        for pr in self.profiles[func_name][1:]:
            combined.add(pr)

        return combined

    def print_stats(self, func_name: Optional[str] = None, top_n: int = 10):
        """Print profiling statistics."""
        if func_name:
            stats = self.get_stats(func_name)
            if stats:
                console.emit(f"\nProfile for {func_name}:")
                console.emit(f"Total calls: {self.call_counts[func_name]}")
                console.emit(f"Total time: {self.total_times[func_name]:.3f}s")
                console.emit(
                    f"Avg time per call: {self.total_times[func_name] / self.call_counts[func_name]:.3f}s"
                )
                console.emit("\nDetailed stats:")
                stats.sort_stats("cumulative").print_stats(top_n)
        else:
            # Print all functions
            for name in self.profiles:
                self.print_stats(name, top_n)

    def get_report(self) -> Dict[str, Any]:
        """Get a summary report of all profiled functions."""
        report = {}
        for func_name in self.profiles:
            stats = self.get_stats(func_name)

            # Get top time consumers
            s = io.StringIO()
            stats.stream = s
            stats.sort_stats("cumulative").print_stats(10)

            report[func_name] = {
                "call_count": self.call_counts[func_name],
                "total_time": self.total_times[func_name],
                "avg_time": self.total_times[func_name] / self.call_counts[func_name],
                "profile": s.getvalue(),
            }

        return report


# Global profiler instance
_global_profiler = FunctionProfiler()


def profile_function(func: Callable) -> Callable:
    """
    Decorator to profile a function using the global profiler.

    Example
    -------
    >>> @profile_function
    ... def my_function(x):
    ...     return sum(range(x))
    """
    return _global_profiler.profile(func)


def get_profile_report() -> Dict[str, Any]:
    """Get profiling report from global profiler."""
    return _global_profiler.get_report()


def print_profile_stats(func_name: Optional[str] = None):
    """Print profiling statistics from global profiler."""
    _global_profiler.print_stats(func_name)


@contextmanager
def profile_block(name: str):
    """
    Context manager for profiling a code block.

    Example
    -------
    >>> with profile_block("data_processing"):
    ...     # Some expensive operations
    ...     data = process_data()
    """
    pr = cProfile.Profile()
    pr.enable()
    start_time = time.time()

    try:
        yield
    finally:
        pr.disable()
        end_time = time.time()

        console.emit(f"\nProfile for block '{name}':")
        console.emit(f"Total time: {end_time - start_time:.3f}s")

        s = io.StringIO()
        ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
        ps.print_stats(10)
        console.emit(s.getvalue())


def profile_module(module_name: str, pattern: str = "*") -> FunctionProfiler:
    """
    Profile all matching functions in a module.

    Parameters
    ----------
    module_name : str
        Name of module to profile
    pattern : str
        Pattern to match function names

    Returns
    -------
    FunctionProfiler
        Its ``get_report()`` has the results
    """
    import fnmatch
    import importlib

    module = importlib.import_module(module_name)
    profiler = FunctionProfiler()

    # Wrap all matching functions
    wrapped_functions = []
    for name in dir(module):
        if fnmatch.fnmatch(name, pattern):
            obj = getattr(module, name)
            if callable(obj) and not name.startswith("_"):
                # Replace with profiled version
                profiled = profiler.profile(obj)
                setattr(module, name, profiled)
                wrapped_functions.append(name)

    console.emit(f"Profiling {len(wrapped_functions)} functions in {module_name}")
    console.emit(f"Wrapped: {', '.join(wrapped_functions)}")
    console.emit(
        "\nRun your code now. Call get_report() of the returned profiler when done."
    )

    return profiler


class LineProfiler:
    """
    Line-by-line profiler for detailed analysis.

    Note: This is a simplified version. For production use,
    consider using the line_profiler package.
    """

    def __init__(self):
        self.timings = {}

    def profile_lines(self, func: Callable) -> Callable:
        """Profile a function line by line."""
        import inspect

        @wraps(func)
        def wrapper(*args, **kwargs):
            # Get source lines
            source_lines = inspect.getsourcelines(func)[0]

            # This is a simplified implementation
            # Real line profiling requires bytecode instrumentation
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()

            # Store timing
            func_name = func.__name__
            if func_name not in self.timings:
                self.timings[func_name] = []

            self.timings[func_name].append(
                {"total_time": end_time - start_time, "source": source_lines}
            )

            return result

        return wrapper

    def print_timings(self, func_name: str):
        """Print line timings for a function."""
        if func_name not in self.timings:
            console.emit(f"No timings for {func_name}")
            return

        timing = self.timings[func_name][-1]  # Most recent
        console.emit(f"\nLine timings for {func_name}:")
        console.emit(f"Total time: {timing['total_time']:.3f}s")
        console.emit("\nSource code:")
        for i, line in enumerate(timing["source"]):
            console.emit(f"{i + 1:4d}: {line.rstrip()}")


# Memory profiling utilities
def get_memory_usage():
    """Get current memory usage in MB."""
    try:
        import psutil

        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024
    except ImportError:
        return None


@contextmanager
def track_memory(name: str):
    """
    Track memory usage for a code block.

    Example
    -------
    >>> with track_memory("data_loading"):
    ...     data = load_large_dataset()
    """
    start_mem = get_memory_usage()

    try:
        yield
    finally:
        end_mem = get_memory_usage()
        if start_mem and end_mem:
            console.emit(f"\nMemory usage for '{name}':")
            console.emit(f"Start: {start_mem:.1f} MB")
            console.emit(f"End: {end_mem:.1f} MB")
            console.emit(f"Delta: {end_mem - start_mem:+.1f} MB")
