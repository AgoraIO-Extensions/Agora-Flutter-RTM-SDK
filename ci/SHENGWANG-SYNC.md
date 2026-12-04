# Shengwang Flutter RTM

Source: AgoraIO-Extensions/Agora-Flutter-RTM-SDK, development branch dev/2.3.1.
Target: AgoraIO-Extensions/Shengwang-Flutter-RTM-SDK, matching development branch.
Dart package: shengwang_rtm; public import: package:shengwang_rtm/shengwang_rtm.dart.

Run `run_sync_shengwang.yml` on the source development branch once the workflow
is available on the default branch. The target repository and development branch
must already exist. The existing GH_TOKEN organization credential needs target
repository access; credentials are never copied between repositories by this job.

The job converts a tracked source checkout, copies it onto the target checkout
and opens a migration PR. It never resets/pushes the target base branch and does
not merge, tag, publish, generate API code or send notifications. Repeat runs
update the same PR or report no changes. Source main is not a sync destination.

Native/Iris coordinates, native plugin class registrations, method-channel names
and generated Native API filenames are retained, following the existing RTC
brand conversion model. This is a Dart branding conversion, not evidence of a
different regional Native binary. Verify regional Native dependencies, App ID,
signing and pub.dev publisher access before building/testing/publishing the
Chinese candidate. The target repository needs its own CI/build credentials.

The Shengwang release template should contain migration -> PR merge verification
-> Android/iOS Demo -> real QA -> explicit release. Reuse the source dependency
adaptation review only when its exact snapshot is valid; brand conversion and CI
success do not certify QA. Keep the Agora template and old releases intact.
