#!/usr/bin/env ruby
require 'yaml'

PINNED_ACTION = /\A[^@\s]+\/[^@\s]+@[0-9a-f]{40}\z/i

def check_reference(reference, context, problems)
  return if reference.nil? || reference.start_with?('./')

  if reference.start_with?('docker://')
    unless /@sha256:[0-9a-f]{64}\z/i.match?(reference)
      problems << "#{context}: pin external Docker actions to an image digest"
    end
  elsif !PINNED_ACTION.match?(reference)
    problems << "#{context}: pin external actions and workflows to a full commit SHA"
  end
  if reference.downcase.start_with?('actions/upload-artifact@')
    problems << "#{context}: downloadable Actions artifacts are disabled"
  end
end

def check_workflow(path, problems)
  workflow = YAML.safe_load(File.read(path), aliases: true)
  unless workflow['permissions'] == { 'contents' => 'read' }
    problems << "#{path}: use contents: read as the workflow default"
  end

  workflow.fetch('jobs').each do |name, job|
    context = "#{path}: jobs.#{name}"
    if job['permissions'].is_a?(String)
      problems << "#{context}: declare job permissions individually"
    end
    if job.key?('runs-on') && job['runs-on'] != 'ubuntu-24.04'
      problems << "#{context}: use the ubuntu-24.04 runner"
    end
    check_reference(job['uses'], context, problems)

    job.fetch('steps', []).each_with_index do |step, index|
      step_context = "#{context}.steps[#{index}]"
      reference = step['uses']
      check_reference(reference, step_context, problems)
      action = reference.to_s.split('@', 2).first.to_s.downcase
      if action == 'actions/checkout' && step.dig('with', 'persist-credentials') != false
        problems << "#{step_context}: disable checkout credential persistence"
      end
      next unless action == 'docker/build-push-action'

      env = workflow.fetch('env', {}).merge(job.fetch('env', {})).merge(step.fetch('env', {}))
      unless env['DOCKER_BUILD_RECORD_UPLOAD'].to_s == 'false'
        problems << "#{step_context}: disable Docker build record upload"
      end
    end
  end
end

problems = []
paths = Dir.glob(File.expand_path('../.github/workflows/*.{yml,yaml}', __dir__))
abort 'No workflows found' if paths.empty?

paths.each { |path| check_workflow(path, problems) }
abort problems.join("\n") unless problems.empty?
