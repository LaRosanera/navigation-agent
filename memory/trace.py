# Semantic action trace for one navigation run.
#
# Responsibilities:
# - Record role, skill/action name, URL, and action outcome.
# - Preserve enough context to support debugging and skill recording.
# - Produce the ordered trace range used to draft reusable skills.
#
# TODO:
# - Keep trace entries serializable and append-safe.