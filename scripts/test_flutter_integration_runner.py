"""Check dependency-only retries without Flutter, network or a simulator."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class RunnerTest(unittest.TestCase):
    def run_fixture(self, failures, code=69, test_code=0, device=''):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            (root / 'test_shard/integration_test_app').mkdir(parents=True)
            shutil.copy2(Path(__file__).with_name('run_flutter_integration_test.sh'),
                         root / 'scripts/run.sh')
            binary = root / 'bin'
            binary.mkdir()
            flutter = binary / 'flutter'
            flutter.write_text('''#!/usr/bin/env bash
set -eu
echo "$*" >> "$RUNNER_TEST_STATE/calls"
if [[ "$1" == pub ]]; then
  n=0
  [[ ! -f "$RUNNER_TEST_STATE/count" ]] || n=$(cat "$RUNNER_TEST_STATE/count")
  n=$((n + 1)); echo "$n" > "$RUNNER_TEST_STATE/count"
  [[ "$n" -gt "$RUNNER_TEST_FAILURES" ]] || exit "$RUNNER_TEST_CODE"
else
  exit "$RUNNER_TEST_TEST_CODE"
fi
''')
            flutter.chmod(0o755)
            sleep = binary / 'sleep'
            sleep.write_text('#!/usr/bin/env bash\nexit 0\n')
            sleep.chmod(0o755)
            environment = dict(os.environ, PATH=str(binary) + os.pathsep + os.environ['PATH'],
                               RUNNER_TEST_STATE=str(root), RUNNER_TEST_FAILURES=str(failures),
                               RUNNER_TEST_CODE=str(code), RUNNER_TEST_TEST_CODE=str(test_code),
                               CI_SIMULATOR_UDID=device)
            result = subprocess.run(['bash', str(root / 'scripts/run.sh'), 'ios'],
                                    env=environment, capture_output=True, text=True)
            return result.returncode, (root / 'calls').read_text().splitlines()

    def test_transient_network_retries_only_pub(self):
        code, calls = self.run_fixture(1)
        self.assertEqual(code, 0)
        self.assertEqual(sum(c.startswith('pub ') for c in calls), 2)
        self.assertEqual(sum(c.startswith('test ') for c in calls), 2)
        self.assertTrue(all('--no-pub' in c for c in calls if c.startswith('test ')))

    def test_solver_error_is_not_retried(self):
        code, calls = self.run_fixture(1, code=1)
        self.assertEqual((code, len(calls)), (1, 1))

    def test_permanent_network_failure_is_bounded(self):
        code, calls = self.run_fixture(9)
        self.assertEqual((code, len(calls)), (69, 3))

    def test_tests_are_never_retried(self):
        code, calls = self.run_fixture(0, test_code=1)
        self.assertEqual((code, len(calls)), (1, 2))

    def test_ios_uses_the_booted_device_only_for_integration(self):
        code, calls = self.run_fixture(0, device='fixture-device')
        self.assertEqual(code, 0)
        self.assertNotIn('-d fixture-device', calls[1])
        self.assertIn('-d fixture-device', calls[2])


if __name__ == '__main__':
    unittest.main()
