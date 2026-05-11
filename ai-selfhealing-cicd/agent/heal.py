"""
heal.py — Core AI Self-Healing Agent
Triggered automatically by Jenkins on pipeline failure.
"""

import os
import sys
from log_extractor import extract_logs
from gemini_client import analyze_with_gemini


def main():
    print("\n" + "=" * 60)
    print("🤖 AI SELF-HEALING AGENT TRIGGERED")
    print("=" * 60)

    # Step 1: Extract logs
    log_file = os.environ.get("BUILD_LOG_FILE", "/var/jenkins_home/jobs/build.log")
    print(f"\n📋 Extracting last 50 lines from: {log_file}")

    logs = extract_logs(log_file, lines=50)

    if not logs:
        print("⚠️  No logs found. Skipping analysis.")
        sys.exit(0)

    print(f"✅ Extracted {len(logs.splitlines())} lines of logs.")

    # Step 2: Send to Gemini for analysis
    print("\n🔍 Sending logs to Gemini API for root-cause analysis...")
    result = analyze_with_gemini(logs)

    if not result:
        print("⚠️  Gemini API returned no response. Manual investigation required.")
        sys.exit(1)

    # Step 3: Print structured fix to Jenkins console
    print("\n" + "=" * 60)
    print("🛠️  ROOT CAUSE ANALYSIS & FIX")
    print("=" * 60)
    print(result)
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
