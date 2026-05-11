"""
gemini_client.py — Google Gemini API Integration
Sends sanitized build logs and returns structured root-cause analysis.
"""

import os
import json
import urllib.request
import urllib.error


GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"

PROMPT_TEMPLATE = """
You are a senior DevOps engineer and CI/CD expert.

A Jenkins build pipeline has failed. Analyze the following build logs and provide:

1. ROOT CAUSE: What exactly caused the failure (be specific)
2. EXPLANATION: Why this happens
3. FIX (3 steps): Exact steps to resolve this issue

Be concise, technical, and actionable. Format your response clearly with the 3 sections above.

--- BUILD LOGS (last 50 lines) ---
{logs}
--- END OF LOGS ---
"""


def analyze_with_gemini(logs: str) -> str:
    """
    Send logs to Gemini API and return root-cause analysis.
    Returns empty string if API call fails.
    """
    api_key = os.environ.get("GEMINI_API_KEY", "")

    if not api_key:
        print("❌ GEMINI_API_KEY environment variable not set.")
        return ""

    prompt = PROMPT_TEMPLATE.format(logs=logs)

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 512
        }
    }

    url = f"{GEMINI_API_URL}?key={api_key}"
    data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            text = result["candidates"][0]["content"]["parts"][0]["text"]
            return text.strip()

    except urllib.error.HTTPError as e:
        print(f"❌ Gemini API HTTP error: {e.code} - {e.reason}")
        return ""
    except urllib.error.URLError as e:
        print(f"❌ Gemini API connection error: {e.reason}")
        return ""
    except (KeyError, IndexError) as e:
        print(f"❌ Unexpected Gemini response format: {e}")
        return ""
    except Exception as e:
        print(f"❌ Gemini API error: {e}")
        return ""
