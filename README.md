# AI Weekly Digest

An automated system for curating and generating weekly AI news digests.

## Overview

This project fetches AI-related news from various sources, analyzes the content, and generates a curated weekly digest in a consistent style.

## Project Structure

```
ai-weekly-digest/
├── src/
│   ├── fetch_news.py        # Fetches AI news from configured sources
│   └── analyze_and_write.py # Analyzes content and generates digest
├── config/
│   ├── sources.json         # News source configurations
│   └── style_guide.md       # Writing style guidelines
├── output/                  # Generated digest files
└── README.md
```

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your sources in `config/sources.json`

4. Add your API keys to `.env` file

## Usage

```bash
# Fetch latest news
python src/fetch_news.py

# Generate weekly digest
python src/analyze_and_write.py
```

## Configuration

- **sources.json**: Define your news sources and their API configurations
- **style_guide.md**: Customize the writing style for generated content

## Output

Generated digests are saved to the `output/` directory in both JSON and Markdown formats.
