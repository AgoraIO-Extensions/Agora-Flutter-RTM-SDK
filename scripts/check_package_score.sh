#!/usr/bin/env bash
set -euo pipefail

# Match the existing analyzer container's Pana/Flutter versions and its allowed
# point deficit. A fork needs no checks:write permission to enforce this gate.
dart pub global activate pana 0.23.5
dart pub global run pana --flutter-sdk "${FLUTTER_ROOT:?Flutter SDK is required}" --exit-code-threshold 20 --json .
