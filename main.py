# Command-line entry point for the navigation agent.
#
# This module will provide commands for:
# - Running a natural-language goal.
# - Recording or learning a reusable skill.
# - Saving a successfully learned or recovered skill.
# - Listing available skills.
#
# TODO:
# - Parse CLI arguments and print concise command usage.
# - Coordinate browser setup, model calls, execution, tracing, and logging.
# - Use a per-run timestamped directory under logs/runs/.