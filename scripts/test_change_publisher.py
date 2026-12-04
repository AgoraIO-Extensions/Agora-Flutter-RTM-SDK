"""Offline conversion regression: package identity, ABI, repeatability and generator."""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).with_name('change_publisher.py')
spec = importlib.util.spec_from_file_location('change_publisher', MODULE)
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)


class ConversionTest(unittest.TestCase):
    def test_conversion(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = {
                'pubspec.yaml': 'name: agora_rtm\n  package: io.agora.agorartm.agora_rtm\n',
                'example/pubspec.yaml': 'name: agora_rtm_example\n  agora_rtm:\n    path: ../\n',
                'lib/agora_rtm.dart': "export 'src/agora_rtm_client.dart';\n",
                'lib/src/agora_rtm_client.dart': "import 'package:agora_rtm/agora_rtm.dart';\n",
                'ios/agora_rtm.podspec': "s.dependency 'Agora-Rtm/RtmBasic', '2.3.1'\n",
                'ci/run_update_deps.sh': 'dep_file_ios=ios/agora_rtm.podspec\n',
                'scripts/terra/renderer.ts': '"agora_rtm.dart"; "agora_rtm_client"; "package:agora_rtm/src/x.dart"',
                'ios/Classes/plugin.m': '@"agora_rtm"; AgoraRtmClient;\n',
                'binary.bin': b'\xff\x00',
            }
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content if isinstance(content, bytes) else content.encode())
            subprocess.run(['git', 'init', '-q', str(root)], check=True)
            subprocess.run(['git', 'add', '.'], cwd=root, check=True)
            publisher.convert(root)
            self.assertTrue((root / 'lib/shengwang_rtm.dart').exists())
            self.assertTrue((root / 'ios/shengwang_rtm.podspec').exists())
            self.assertIn('name: shengwang_rtm', (root / 'pubspec.yaml').read_text())
            self.assertIn('io.agora.agorartm.agora_rtm', (root / 'pubspec.yaml').read_text())
            self.assertIn('  shengwang_rtm:', (root / 'example/pubspec.yaml').read_text())
            self.assertIn('package:shengwang_rtm/shengwang_rtm.dart',
                          (root / 'lib/src/agora_rtm_client.dart').read_text())
            self.assertIn('"agora_rtm_client"', (root / 'scripts/terra/renderer.ts').read_text())
            self.assertIn('"shengwang_rtm.dart"', (root / 'scripts/terra/renderer.ts').read_text())
            self.assertEqual((root / 'ios/Classes/plugin.m').read_text(), files['ios/Classes/plugin.m'])
            self.assertEqual((root / 'binary.bin').read_bytes(), files['binary.bin'])
            subprocess.run(['git', 'add', '-A'], cwd=root, check=True)
            before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*')
                      if p.is_file() and '.git' not in p.parts}
            publisher.convert(root)
            self.assertEqual(before, {p.relative_to(root): p.read_bytes() for p in root.rglob('*')
                                     if p.is_file() and '.git' not in p.parts})


if __name__ == '__main__':
    unittest.main()
