#!/usr/bin/env python3
"""Convert a tracked Flutter RTM checkout to the Shengwang Dart package.

Native SDK names, Java registrations, C symbols and generated API filenames stay
unchanged: they are ABI identifiers, not the Dart package identity.
"""
import re
import subprocess
from pathlib import Path


def convert(root):
    root = Path(root)
    names = subprocess.check_output(
        ['git', 'ls-files', '-z'], cwd=root
    ).decode().split('\0')
    excluded = {
        'scripts/change_publisher.py', 'scripts/test_change_publisher.py',
        '.github/workflows/run_sync_shengwang.yml', 'ci/SHENGWANG-SYNC.md',
    }
    for name in filter(None, names):
        path = root / name
        if name in excluded or not path.is_file() or path.is_symlink():
            continue
        try:
            original = path.read_text()
        except UnicodeError:
            continue
        text = original.replace('package:agora_rtm/', 'package:shengwang_rtm/')
        text = text.replace('package:agora_rtm_example/', 'package:shengwang_rtm_example/')
        text = text.replace('/agora_rtm.dart', '/shengwang_rtm.dart')
        text = text.replace('AgoraIO-Extensions/Agora-Flutter-RTM-SDK',
                            'AgoraIO-Extensions/Shengwang-Flutter-RTM-SDK')
        if path.name == 'pubspec.yaml':
            text = re.sub(r'(?m)^(name: |\s+)agora_rtm(?=[:\s_]|$)',
                          r'\1shengwang_rtm', text)
            text = text.replace('www.agora.io', 'www.shengwang.cn')
            text = text.replace('Agora Real Time Message', 'Shengwang Real Time Message')
        if name.startswith('.github/') or path.suffix == '.md':
            text = text.replace('agora_rtm', 'shengwang_rtm')
        if name.startswith(('ci/', 'scripts/')):
            text = text.replace('agora_rtm.podspec', 'shengwang_rtm.podspec')
            # The renderer must continue using Native API filenames under src/.
            text = text.replace('"agora_rtm.dart"', '"shengwang_rtm.dart"')
        if path.suffix == '.podspec':
            text = text.replace('agora_rtm.podspec', 'shengwang_rtm.podspec')
            text = text.replace("'Agora' => 'developer@agora.io'",
                                "'Shengwang' => 'developer@shengwang.cn'")
        if name == 'example/ios/RunnerTests/RunnerTests.m':
            text = text.replace('@import agora_rtm;', '@import shengwang_rtm;')
        if name == 'example/ios/Runner/Info.plist':
            text = text.replace('agora_rtm_example', 'shengwang_rtm_example')
        if text != original:
            path.write_text(text)
    for old, new in [('lib/agora_rtm.dart', 'lib/shengwang_rtm.dart'),
                     ('ios/agora_rtm.podspec', 'ios/shengwang_rtm.podspec')]:
        source, target = root / old, root / new
        if source.exists():
            if target.exists():
                raise RuntimeError(f'Refusing to overwrite {new}')
            source.rename(target)


if __name__ == '__main__':
    convert(Path(__file__).resolve().parent.parent)
