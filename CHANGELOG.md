# Changelog

All notable changes to `scitex-benchmark` are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

- `profile_module()` names the right place for its results, `get_report()` of the profiler that
  it returns. It named `get_profile_report()`, which does not have them.
- The skill pages and the README name only what exists: `@benchmark`, `Monitor`, `profile_call`
  and a command line do not. They say that `track_performance` needs `start_monitoring()`. A test
  runs every example.
- Fix benchmarks over several sizes: `sizes` was only a label, and every row measured
  the same data. The test data generator now receives the size; several sizes with a
  generator that takes none raise `ValueError`. The built-in I/O and statistics suites
  now really measure the sizes they name.
- Fix `compare_implementations()`: each implementation got other random data, and one
  that changed its input changed it for later runs. All get the same data now, and
  `sizes` is no longer ignored.
- Fix profiling after a profiled function failed ("Another profiling tool is already
  active"), and a deadlock when an alert handler read the statistics.

## [0.1.3]

- Initial CHANGELOG entry — see git log for prior history.
