# Prompt construction for goal-driven browser navigation.
#
# Responsibilities:
# - Include the current goal and available skill list.
# - Include the pruned browser snapshot and short rolling history.
# - Ask the model for one valid action or skill invocation.
#
# TODO:
# - Keep prompts deterministic where practical.
# - Reserve explicit sections for goal, skills, observation, and history.