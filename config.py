# Central configuration for the navigation agent.
#
# This module will define model selection and generation limits, the Ollama
# context-window size, the maximum number of agent steps per run, filesystem
# paths for data/log storage, and the browser action allowlist.
#
# TODO:
# - Keep environment-specific values configurable without hard-coding secrets.
# - Define a default persistent browser-profile path.
# - Define a default skill and skill-history directory.
# - Define the confirmed and automatically allowed domains/actions.