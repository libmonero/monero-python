#!/usr/bin/env bash
# The coverage of a test shard of Linux as lcov tracefiles, which test-coverage.yml merges with the ones of the other shards. Run it at the root
# of the workspace, after the tests, where the build with the coverage is (the module in build/, monero-cpp in external/monero-cpp/build/): the
# .gcda that the tests wrote are next to the .gcno of the build.
#
#   coverage/coverage.info             the code of the module (the bindings)
#   coverage/coverage_monero_cpp.info  the code of monero-cpp
#
# The folder coverage/ is ignored by git, as is everything else that the coverage makes (the intermediate coverage_full.info too).
#
# The paths are made relative to the root, since the shards are made on different machines and in containers whose root is not the same one.
#
#   BUILD_DIR         the folder of the module, build/release by default (build/coverage for the one of VS Code)
#   SKIP_MONERO_CPP   1 does not capture monero-cpp, as when it was built without the coverage (pytest_coverage.sh says so)
set -euo pipefail

build=${BUILD_DIR:-build/release}
ignore=mismatch,mismatch,inconsistent,source,source,gcov,gcov
out=coverage

mkdir -p "$out"

lcov --capture --directory "$build" --ignore-errors "$ignore" --output-file "$out/coverage_full.info"
lcov --ignore-errors unused,unused --remove "$out/coverage_full.info" '/usr/*' '*/external/*' '*/pybind11/*' '*monero-cpp/*' '*monero-project/*' --output-file "$out/coverage.info"
sed -i "s|$(pwd)/||g" "$out/coverage.info"

if [ "${SKIP_MONERO_CPP:-0}" != 1 ]; then
    lcov --capture --directory external/monero-cpp/build --directory "$build" --ignore-errors "$ignore" --output-file "$out/coverage_monero_cpp_full.info"
    lcov --ignore-errors unused,unused --extract "$out/coverage_monero_cpp_full.info" '*/monero-cpp/src/*' --output-file "$out/coverage_monero_cpp.info"
    sed -i "s|$(pwd)/||g" "$out/coverage_monero_cpp.info"
fi
