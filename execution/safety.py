# Safety checks for browser actions.
#
# Responsibilities:
# - Restrict navigation and actions to an explicit allowlist.
# - Require confirmation for sensitive or user-gated operations.
# - Block actions that target password fields or expose credentials.
#
# TODO:
# - Define confirmation behavior for CLI and headless modes.
# - Ensure sensitive fields are detected before any input is sent.