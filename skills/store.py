# Skill persistence and version management.
#
# Responsibilities:
# - Load, save, and list skills under data/skills/.
# - Preserve prior versions under data/skills_history/.
# - Use atomic writes so interrupted saves do not corrupt skill JSON.
#
# TODO:
# - Resolve skill names safely and reject path traversal.
# - Define JSON formatting and version naming conventions.
