# Persistent Chromium browser lifecycle and tab management.
#
# Responsibilities:
# - Start Chromium with a persistent browser profile.
# - Open, reuse, close, and switch between tabs.
# - Navigate to URLs and expose the active page to the rest of the agent.
# - Preserve cookies and login state in data/browser_profile/.
#
# TODO:
# - Keep Playwright resources tied to a clear startup/shutdown lifecycle.
# - Prevent tabs or browser processes from leaking between runs.