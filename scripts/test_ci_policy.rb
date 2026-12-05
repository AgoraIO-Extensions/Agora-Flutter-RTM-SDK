require 'yaml'

root = File.expand_path('..', __dir__)
external = YAML.load_file(File.join(root, '.github/workflows/on_pr_external.yml'))
events = external['on'] || external[true]
raise 'Privileged PR trigger must not return' if events.key?('pull_request_target')
raise 'Fork runs require a fresh maintainer label event' unless events.dig('pull_request', 'types') == ['labeled']
raise 'Fork token must be read-only' unless external['permissions'] == { 'contents' => 'read' }
job = external.fetch('jobs').fetch('run_test')
raise 'Fork secrets must not be forwarded' if job.key?('secrets')
raise 'Full test matrix must be reused' unless job['uses'] == './.github/workflows/run_test.yml'
raise 'Approval label must remain required' unless job['if'].include?('ci:schedule_run_ci')

shared = YAML.load_file(File.join(root, '.github/workflows/run_test.yml'))
shared_events = shared['on'] || shared[true]
raise 'Public smoke tests cannot require an App ID secret' unless shared_events.dig('workflow_call', 'secrets', 'APP_ID', 'required') == false
steps = shared.fetch('jobs').fetch('flutter_codestyle_check').fetch('steps')
publisher = steps.find { |step| step['uses'] == 'axel-op/dart-package-analyzer@v3' }
raise 'Forks must not publish privileged check runs' unless publisher['if'].include?('head.repo.full_name == github.repository')
raise 'Fork scoring gate is missing' unless steps.any? { |step| step['run'] == 'bash scripts/check_package_score.sh' && step['if'].include?('head.repo.full_name != github.repository') }
raise 'Score threshold must remain 20' unless File.read(File.join(root, 'scripts/check_package_score.sh')).include?('--exit-code-threshold 20')
sync = YAML.load_file(File.join(root, '.github/workflows/run_sync_shengwang.yml'))
sync_events = sync['on'] || sync[true]
raise 'Migration must remain manual-only' unless sync_events.keys == ['workflow_dispatch']
raise 'Migration must run on the source repository only' unless sync.dig('jobs', 'sync', 'if').include?('AgoraIO-Extensions/Agora-Flutter-RTM-SDK')
puts 'Read-only fork policy and score-gate regression passed'
