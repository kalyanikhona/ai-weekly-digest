#!/usr/bin/env python3
"""
Analyze fetched AI news and generate a LinkedIn post using Claude API.
Picks top 5 most significant articles and writes in Kalyani's voice.
"""

import json
import os
from datetime import datetime
from pathlib import Path
import anthropic


def load_articles():
    """Load fetched articles from JSON."""
    articles_path = Path(__file__).parent.parent / "output" / "fetched_articles.json"

    if not articles_path.exists():
        raise FileNotFoundError(
            f"No articles found at {articles_path}. Run fetch_news.py first."
        )

    with open(articles_path, "r") as f:
        return json.load(f)


def load_style_guide():
    """Load the LinkedIn style guide."""
    style_path = Path(__file__).parent.parent / "config" / "style_guide.md"

    with open(style_path, "r") as f:
        return f.read()


def analyze_and_select_top_articles(client, articles):
    """Use Claude to analyze articles and select the top 5 most significant."""

    articles_summary = "\n\n".join([
        f"**{i+1}. {a['title']}**\nSource: {a['source']}\nDate: {a['published']}\nSummary: {a['summary'][:500]}..."
        for i, a in enumerate(articles["articles"][:30])  # Limit to top 30 for analysis
    ])

    prompt = f"""Analyze these AI news articles from the past week and select the TOP 5 most significant stories.

Consider:
- Impact on the AI industry and practitioners
- Relevance to Indian tech ecosystem and global trends
- Novelty and newsworthiness
- Potential for engaging LinkedIn discussion

ARTICLES:
{articles_summary}

Return your response as JSON with this structure:
{{
    "top_5": [
        {{
            "rank": 1,
            "title": "Article title",
            "source": "Source name",
            "why_significant": "Brief explanation of why this matters",
            "key_insight": "The main takeaway or insight"
        }}
    ],
    "overall_theme": "What's the overarching narrative this week in AI?"
}}

Return ONLY valid JSON, no other text."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    response_text = response.content[0].text

    # Parse JSON from response
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        # Try to extract JSON if wrapped in markdown
        import re
        json_match = re.search(r'\{[\s\S]*\}', response_text)
        if json_match:
            return json.loads(json_match.group())
        raise ValueError("Could not parse Claude's response as JSON")


def generate_linkedin_post(client, analysis, style_guide):
    """Generate a LinkedIn post using the style guide and selected articles."""

    top_articles = "\n".join([
        f"{a['rank']}. {a['title']} ({a['source']})\n   Why it matters: {a['why_significant']}\n   Key insight: {a['key_insight']}"
        for a in analysis["top_5"]
    ])

    prompt = f"""You are writing a LinkedIn post as Kalyani, an AI thought leader.

STYLE GUIDE (follow this exactly):
{style_guide}

THIS WEEK'S TOP AI NEWS:
{top_articles}

OVERALL THEME: {analysis['overall_theme']}

Write a LinkedIn post that:
1. Follows Kalyani's voice and style guide EXACTLY
2. Highlights the most significant developments from this week
3. Provides Kalyani's unique perspective/take on what these mean
4. Uses one of the 4 content pillars from the style guide
5. Includes a hook, body with bullet points, and engaging close
6. Is between 150-300 words
7. Ends with a question to drive engagement

The post should feel like Kalyani's weekly AI digest - insightful, specific, and conversation-starting.

Write ONLY the LinkedIn post, ready to publish. No preamble or explanation."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text


def save_output(post_content, analysis):
    """Save the generated post and analysis."""
    output_dir = Path(__file__).parent.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    date_str = datetime.now().strftime("%Y-%m-%d")

    # Save LinkedIn post
    post_path = output_dir / f"linkedin_post_{date_str}.md"
    with open(post_path, "w") as f:
        f.write(f"# AI Weekly Digest - {date_str}\n\n")
        f.write("## LinkedIn Post\n\n")
        f.write(post_content)
        f.write("\n\n---\n\n")
        f.write("## Analysis\n\n")
        f.write(f"**Overall Theme:** {analysis['overall_theme']}\n\n")
        f.write("### Top 5 Stories\n\n")
        for a in analysis["top_5"]:
            f.write(f"**{a['rank']}. {a['title']}** ({a['source']})\n")
            f.write(f"- Why significant: {a['why_significant']}\n")
            f.write(f"- Key insight: {a['key_insight']}\n\n")

    print(f"LinkedIn post saved to: {post_path}")
    return post_path


def main():
    """Main function to analyze news and generate LinkedIn post."""

    # Check for API key
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "ANTHROPIC_API_KEY environment variable not set. "
            "Add it to your .env file or export it."
        )

    print("\n=== AI Weekly Digest Generator ===\n")

    # Initialize Claude client
    client = anthropic.Anthropic(api_key=api_key)

    # Load data
    print("Loading fetched articles...")
    articles = load_articles()
    print(f"Found {articles['total_articles']} articles from {articles['fetched_at']}")

    print("\nLoading style guide...")
    style_guide = load_style_guide()

    # Analyze and select top articles
    print("\nAnalyzing articles with Claude...")
    analysis = analyze_and_select_top_articles(client, articles)
    print(f"Theme identified: {analysis['overall_theme']}")

    # Generate LinkedIn post
    print("\nGenerating LinkedIn post...")
    post_content = generate_linkedin_post(client, analysis, style_guide)

    # Save output
    print("\nSaving output...")
    output_path = save_output(post_content, analysis)

    print("\n=== Done! ===")
    print(f"\nYour LinkedIn post is ready at: {output_path}")
    print("\n--- Preview ---\n")
    print(post_content)

    return post_content


if __name__ == "__main__":
    main()
