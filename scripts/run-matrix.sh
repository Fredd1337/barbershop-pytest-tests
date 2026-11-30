#!/usr/bin/env bash
set -u

result=0

run_profile() {
  local profile="$1"
  shift
  local output="test-results/$profile"
  uv run --locked pytest --output "$output/artifacts" \
    --junitxml "$output/junit.xml" --html "$output/index.html" "$@" || result=1
}

run_profile api tests/api
run_profile chromium --browser chromium tests/booking
run_profile webkit-393 --browser webkit --device "iPhone 14 Pro" --mobile-width 393 tests/booking
run_profile webkit-440 --browser webkit --device "iPhone 14 Pro" --mobile-width 440 tests/booking

exit "$result"
