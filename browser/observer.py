# Browser-state observation and snapshot preparation.
#
# Responsibilities:
# - Capture an accessibility/ARIA snapshot in Playwright "ai" mode.
# - Prune non-interactive or irrelevant elements from the snapshot.
# - Assign stable element references for the executor.
# - Estimate or count snapshot tokens before sending it to the model.
#
# TODO:
# - Document the snapshot format and reference lifecycle.
# - Define limits for snapshot depth and token size.