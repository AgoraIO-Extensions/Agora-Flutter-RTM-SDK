#!/usr/bin/env bash
set -euo pipefail

MY_PATH=$(cd "$(dirname "$0")" && pwd)
PLATFORM=${1:?Expected android or ios}

report_native_crash() {
    status=$?
    if [[ ${status} -ne 0 && ${PLATFORM} == "android" ]] && command -v adb >/dev/null; then
        adb logcat -b crash -d -t 150 2>/dev/null |
            sed -E '/credential|token|secret|password|cookie|crumb|webhook|curl|[Ee][Nn][Vv]/Id' || true
    fi
    exit "${status}"
}
trap report_native_crash EXIT

case "${PLATFORM}" in
    android|ios) ;;
    *) echo 'Expected android or ios integration platform' >&2; exit 2 ;;
esac

pushd "${MY_PATH}/../test_shard/integration_test_app"
for attempt in 1 2 3; do
    if flutter pub get --verbose; then
        break
    else
        status=$?
    fi
    # Pub exit 69 is an unavailable network resource. Keep the populated cache
    # for a bounded retry; dependency-solving and test failures are never retried.
    if [[ ${status} -ne 69 || ${attempt} -eq 3 ]]; then
        exit "${status}"
    fi
    echo "Pub network unavailable (exit 69); retrying dependency fetch (${attempt}/3)." >&2
    sleep "$((attempt * 5))"
done
flutter test --no-pub --verbose
if [[ ${PLATFORM} == "ios" && -n ${CI_SIMULATOR_UDID:-} ]]; then
    flutter test integration_test/integration_test.dart --no-pub --reporter expanded --verbose -d "$CI_SIMULATOR_UDID"
else
    flutter test integration_test/integration_test.dart --no-pub --reporter expanded --verbose
fi
popd
