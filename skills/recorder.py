# Recorder for converting an action trace into a draft skill.
#
# Responsibilities:
# - Convert a selected trace range into ordered skill steps.
# - Strip ephemeral element references that should not be replayed directly.
# - Produce a draft that can be reviewed before it is saved.
#
# TODO:
# - Preserve semantic intent while removing run-specific values.
