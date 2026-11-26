
DEFAULT_CONFIG = """\
[company]
name = "AETHER Blender Studio"
description = "Personal AI-powered Blender production company"
max_agents = 10

[provider]
name = "groq"
default_model = ""

[runtime]
max_concurrent_agents = 3
max_tool_iterations = 15
task_timeout = 300

[workspace]
directory = "~/AETHER/workspace"

[security]
require_approval_for_deletion = true
require_approval_for_external_actions = true
"""
