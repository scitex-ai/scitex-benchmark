# Changelog

All notable changes to `scitex-benchmark` are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2026-12-31

- Benchmark suites generate inputs for each requested size. A multi-size benchmark requires a size-aware generator.
- The built-in I/O benchmark uses NumPy and removes its temporary files. The statistics suite measures SciPy's Pearson correlation.
- Implementation comparisons use copies of the same inputs and report speedups against the first implementation at each size. Inputs must support deep copying.
- Profiling can continue after a profiled function raises, and alert handlers can read monitor statistics. Elapsed times use a monotonic clock.
- The README and skill guides include tested examples for benchmarking, profiling and monitoring.

## [0.1.6] - 2026-12-09

- Preserve user-requested benchmark and profiler reports on stdout using the SciTeX plain console.
- Declare the SciTeX Logging dependency required by the reporting code.
- Qualify the reviewed source and distribution artifacts before explicitly publishing from main.

## [0.1.3]

- Initial CHANGELOG entry — see git log for prior history.
