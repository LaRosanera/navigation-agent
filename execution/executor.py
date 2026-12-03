# Browser-action execution layer.
#
# Responsibilities:
# - Resolve an action reference to a Playwright locator.
# - Perform the requested browser operation.
# - Return a semantic outcome describing success or failure.
#
# TODO:
# - Keep locator resolution separate from action effects.
# - Return enough outcome detail for tracing and verification.