"""
log_extractor.py — Captures and sanitizes Jenkins build logs
Strips ANSI codes and escapes special characters for safe JSON transmission.
"""

import re
import os


def strip_ansi_codes(text: str) -> str:
    """Remove ANSI escape sequences from log output."""
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


def sanitize_for_json(text: str) -> str:
    """Escape special characters to make log safe for JSON API calls."""
    text = text.replace('\\', '\\\\')
    text = text.replace('"', '\\"')
    text = text.replace('\n', '\\n')
    text = text.replace('\r', '\\r')
    text = text.replace('\t', '\\t')
    return text


def extract_logs(log_file: str, lines: int = 50) -> str:
    """
    Extract the last N lines from a Jenkins build log file.
    Falls back to reading from stdin if file not found.
    """
    try:
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8', errors='replace') as f:
                all_lines = f.readlines()
                last_lines = all_lines[-lines:]
                raw_log = ''.join(last_lines)
        else:
            # Fallback: read from BUILD_LOG env variable (set by Jenkinsfile)
            raw_log = os.environ.get("BUILD_LOG_CONTENT", "")
            if not raw_log:
                print(f"⚠️  Log file not found: {log_file}")
                return ""

        # Sanitize
        clean_log = strip_ansi_codes(raw_log)
        return clean_log

    except Exception as e:
        print(f"❌ Error extracting logs: {e}")
        return ""


def extract_and_sanitize(log_file: str, lines: int = 50) -> str:
    """Extract logs and sanitize for JSON-safe API transmission."""
    logs = extract_logs(log_file, lines)
    return sanitize_for_json(logs)
