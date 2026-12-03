# Pydantic action schemas for model-produced decisions.
#
# Responsibilities:
# - Validate browser actions and their required fields.
# - Define supported navigation, interaction, observation, and completion actions.
# - Define the run_skill action used to invoke a reusable skill.
#
# TODO:
# - Keep schema names aligned with executor action dispatch.
# - Reject unknown actions and missing required parameters.