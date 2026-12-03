# Ollama model client.
#
# Responsibilities:
# - Provide one swappable function that sends a prompt to Ollama.
# - Request structured output matching the action Pydantic schema.
# - Normalize model configuration and response handling.
#
# TODO:
# - Keep provider/model details isolated behind a single public call.
# - Surface model, timeout, and parsing failures clearly.