#!/usr/bin/env python3
"""
Master script to run the complete AI Weekly Digest pipeline.
1. Fetches news from configured sources
2. Analyzes and generates LinkedIn post
"""

import subprocess
import sys
from pathlib import Path
from dotenv import load_dotenv


def run_script(script_name):
    """Run a Python script and return success status."""
    script_path = Path(__file__).parent / "src" / script_name

    print(f"\n{'='*50}")
    print(f"Running: {script_name}")
    print('='*50)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=Path(__file__).parent
    )

    return result.returncode == 0


def main():
    """Run the complete weekly digest pipeline."""

    # Load environment variables from .env file
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print("Loaded environment variables from .env")

    print("\n" + "="*50)
    print("   AI WEEKLY DIGEST - AUTOMATION PIPELINE")
    print("="*50)

    # Step 1: Fetch news
    if not run_script("fetch_news.py"):
        print("\nError: Failed to fetch news. Aborting.")
        sys.exit(1)

    # Step 2: Analyze and write
    if not run_script("analyze_and_write.py"):
        print("\nError: Failed to analyze and write. Aborting.")
        sys.exit(1)

    print("\n" + "="*50)
    print("   PIPELINE COMPLETE!")
    print("="*50)
    print("\nCheck the output/ folder for your LinkedIn post.")


if __name__ == "__main__":
    main()
