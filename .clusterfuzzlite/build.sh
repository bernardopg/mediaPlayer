#!/bin/bash -eu
# Package each Python harness with the scripts it tests. ClusterFuzzLite builds one
# language per project, so tests/fuzz/fuzz_media_format.js only runs in the required job.
for harness in tests/fuzz/fuzz_*.py; do
  compile_python_fuzzer "$harness" --paths tests/fuzz --add-data "scripts:repository/scripts"
done
