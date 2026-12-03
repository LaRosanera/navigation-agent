# Short rolling history for model prompts.
#
# Responsibilities:
# - Retain only recent semantic actions and outcomes.
# - Expose a bounded representation suitable for prompt construction.
# - Prevent token growth from making prompts unmanageable.
#
# TODO:
# - Use a configurable maximum history length or token budget.