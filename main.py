
import os
import json
import time
import urllib.request
import urllib.error
from urllib.parse import urlsplit
import webbrowser
import ollama

from google import genai
from dotenv import load_dotenv

load_dotenv()

LOCAL_MODEL = "qwen3:4b-instruct"
GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_FALLBACK_MODEL = "gemini-2.5-flash"
GEMINI_MAX_ATTEMPTS = 3

LOCAL_SYSTEM = """
You turn the user's request into one exact website URL.

Reply with ONLY the full URL starting with https://
If you cannot confidently identify the exact destination,
reply with exactly: UNKNOWN.

Never invent URLs.
Never return search engine links.
"""

GEMINI_SYSTEM = """
You identify the exact website or webpage the user wants to open.
Use all clues from the entire conversation together, including corrections
and answers to previous questions. Use contextual knowledge, but never invent
a URL or choose a generic homepage just because it matches one clue.

If multiple destinations are plausible, ask one concise, useful clarification
question. Do not repeat a question that has already been answered.
If the destination is clear, return the most direct exact URL you know.

Always return valid JSON in one of these forms:
{"status":"clarify","question":"A concise question"}
{"status":"resolved","url":"https://example.com"}
"""


def is_url(text):
    if not isinstance(text, str) or any(character.isspace() for character in text):
        return False

    try:
        parsed = urlsplit(text)
    except ValueError:
        return False

    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _check_url_with_get(url):
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"User-Agent": "Mozilla/5.0"},
    )

    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return "reachable", f"GET returned HTTP {response.status}"

    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return "not_found", f"GET returned HTTP {error.code}"
        if error.code in (403, 405):
            return "access_restricted", f"GET returned HTTP {error.code}"
        return "http_error", f"GET returned HTTP {error.code}"

    except urllib.error.URLError as error:
        return "connection_failed", str(error.reason)
    except (TimeoutError, OSError) as error:
        return "connection_failed", str(error)


def check_url(url):
    req = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": "Mozilla/5.0"},
    )

    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return "reachable", f"HEAD returned HTTP {response.status}"

    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return "not_found", f"HEAD returned HTTP {error.code}"
        if error.code in (403, 405):
            return _check_url_with_get(url)
        return "http_error", f"HEAD returned HTTP {error.code}"

    except urllib.error.URLError as error:
        return "connection_failed", str(error.reason)
    except (TimeoutError, OSError) as error:
        return "connection_failed", str(error)


def ask_local(request):
    reply = ollama.chat(
        model=LOCAL_MODEL,
        messages=[
            {"role": "system", "content": LOCAL_SYSTEM},
            {"role": "user", "content": request},
        ],
    )

    return reply["message"]["content"].strip()


def is_retryable_gemini_error(error):
    retryable_codes = {408, 429, 500, 502, 503, 504}
    if getattr(error, "code", None) in retryable_codes:
        return True

    if isinstance(error, (TimeoutError, ConnectionError)):
        return True

    retryable_transport_errors = {
        "ConnectError",
        "ConnectTimeout",
        "NetworkError",
        "PoolTimeout",
        "ReadError",
        "ReadTimeout",
        "RemoteProtocolError",
        "TimeoutException",
        "WriteError",
        "WriteTimeout",
    }
    return (
        error.__class__.__module__.startswith(("httpx", "httpcore"))
        and error.__class__.__name__ in retryable_transport_errors
    )


def generate_gemini_content(client, history):
    models = (GEMINI_MODEL, GEMINI_FALLBACK_MODEL)
    last_error = None

    for model_index, model in enumerate(models):
        for attempt in range(1, GEMINI_MAX_ATTEMPTS + 1):
            try:
                return client.models.generate_content(
                    model=model,
                    contents=history,
                    config={
                        "system_instruction": GEMINI_SYSTEM,
                        "response_mime_type": "application/json",
                    },
                )
            except Exception as error:
                if not is_retryable_gemini_error(error):
                    raise

                last_error = error
                if attempt < GEMINI_MAX_ATTEMPTS:
                    delay = 2 ** (attempt - 1)
                    print(
                        f"{model} attempt {attempt}/{GEMINI_MAX_ATTEMPTS} "
                        f"failed ({error}); retrying in {delay}s."
                    )
                    time.sleep(delay)

        if model_index == 0:
            print(
                f"{model} failed after {GEMINI_MAX_ATTEMPTS} attempts; "
                f"switching to {GEMINI_FALLBACK_MODEL}."
            )

    raise RuntimeError(
        f"Both Gemini models failed after {GEMINI_MAX_ATTEMPTS} attempts each. "
        f"Last error: {last_error}"
    ) from last_error


def ask_gemini(client, history, message):
    history.append({"role": "user", "parts": [{"text": message}]})
    response = generate_gemini_content(client, history)

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError as error:
        raise ValueError("Gemini returned invalid JSON.") from error

    if not isinstance(result, dict):
        raise ValueError("Gemini returned an unexpected JSON value.")

    history.append({"role": "model", "parts": [{"text": response.text}]})
    return result


def gemini_navigation(request):
    if not os.getenv("GEMINI_API_KEY"):
        raise ValueError("GEMINI_API_KEY missing.")

    client = genai.Client()
    history = []
    next_message = request

    while True:
        result = ask_gemini(client, history, next_message)

        status = result.get("status")

        if status == "resolved":
            candidate = result.get("url")
            url = candidate.strip() if isinstance(candidate, str) else ""

            if not is_url(url):
                print("Gemini returned an invalid URL.")
                next_message = (
                    "Your previous response did not contain a valid URL. "
                    "Use the clues in the conversation to resolve the destination "
                    "or ask one useful clarification question."
                )
                continue

            check_status, detail = check_url(url)
            if check_status == "reachable":
                return url
            if check_status != "not_found":
                print(
                    f"Not opening unverified URL "
                    f"({check_status}: {detail}): {url}"
                )
                return None

            print(f"URL may not exist ({detail}): {url}")

            next_message = (
                f"The candidate URL {url} returned {detail}. It may be incorrect. "
                "Use all previous clues to suggest a different exact URL, "
                "or ask one useful clarification question."
            )

        elif status == "clarify":
            question = result.get("question")

            if not isinstance(question, str) or not question.strip():
                return None

            print("\nGemini needs clarification:")
            answer = input(question + "\n> ").strip()

            if not answer:
                print("No answer provided.")
                return None

            next_message = f"Answer to your clarification question: {answer}"

        else:
            print("Unexpected Gemini response.")
            return None


def main():
    request = input("What do you want to open? ").strip()

    if not request:
        print("No request provided.")
        return

    # Step 1: Local model
    try:
        local_candidate = ask_local(request)
    except Exception as e:
        print("Local model failed:", e)
        local_candidate = "UNKNOWN"

    url = None
    if is_url(local_candidate):
        check_status, detail = check_url(local_candidate)
        if check_status == "reachable":
            print("Local model found:", local_candidate)
            url = local_candidate
        elif check_status != "not_found":
            print(
                f"Not opening unverified local URL "
                f"({check_status}: {detail}): {local_candidate}"
            )
        else:
            print(f"Local URL may not exist ({detail}): {local_candidate}")

    if not url:
        print("Local model unsure. Asking Gemini...")

        # Step 2: Gemini clarification loop
        try:
            url = gemini_navigation(request)

        except Exception as e:
            print("Gemini failed:", e)
            url = None

    # Step 3: Open destination
    if url:
        print("Opening:", url)
        webbrowser.open(url)
    else:
        print("No reachable destination was confirmed; nothing was opened.")


if __name__ == "__main__":
    main()
