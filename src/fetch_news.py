#!/usr/bin/env python3
"""
Fetch AI news from configured RSS sources.
Filters articles from the past N days and saves to JSON.
"""

import json
import feedparser
from datetime import datetime, timedelta, timezone
from pathlib import Path
import time
from email.utils import parsedate_to_datetime


def load_config():
    """Load sources configuration."""
    config_path = Path(__file__).parent.parent / "config" / "sources.json"
    with open(config_path, "r") as f:
        return json.load(f)


def parse_date(entry):
    """Extract and parse publication date from feed entry."""
    date_fields = ["published", "updated", "created"]

    for field in date_fields:
        if field in entry:
            try:
                return parsedate_to_datetime(entry[field])
            except (ValueError, TypeError):
                pass

        parsed_field = f"{field}_parsed"
        if parsed_field in entry and entry[parsed_field]:
            try:
                return datetime(*entry[parsed_field][:6])
            except (ValueError, TypeError):
                pass

    return None


def fetch_feed(source, days_back, max_articles):
    """Fetch and filter articles from a single RSS feed."""
    print(f"  Fetching: {source['name']}...")

    try:
        feed = feedparser.parse(source["url"])

        if feed.bozo and not feed.entries:
            print(f"    Warning: Could not parse feed for {source['name']}")
            return []

        cutoff_date = datetime.now() - timedelta(days=days_back)
        articles = []

        for entry in feed.entries[:max_articles * 2]:  # Fetch extra to filter
            pub_date = parse_date(entry)

            # Make cutoff_date timezone-aware if pub_date is
            if pub_date:
                if pub_date.tzinfo is not None:
                    cutoff_aware = cutoff_date.replace(tzinfo=timezone.utc)
                    if pub_date < cutoff_aware:
                        continue
                elif pub_date < cutoff_date:
                    continue

            article = {
                "title": entry.get("title", "No title"),
                "link": entry.get("link", ""),
                "summary": entry.get("summary", entry.get("description", "")),
                "published": pub_date.isoformat() if pub_date else None,
                "source": source["name"]
            }
            articles.append(article)

            if len(articles) >= max_articles:
                break

        print(f"    Found {len(articles)} articles")
        return articles

    except Exception as e:
        print(f"    Error fetching {source['name']}: {e}")
        return []


def fetch_all_news():
    """Fetch news from all configured sources."""
    config = load_config()
    settings = config["settings"]

    all_articles = []

    print(f"\nFetching AI news from the past {settings['days_to_fetch']} days...\n")

    for source in config["sources"]:
        if not source.get("enabled", True):
            print(f"  Skipping disabled source: {source['name']}")
            continue

        articles = fetch_feed(
            source,
            settings["days_to_fetch"],
            settings["max_articles_per_source"]
        )
        all_articles.extend(articles)
        time.sleep(1)  # Be polite to servers

    # Sort by date (newest first)
    all_articles.sort(
        key=lambda x: x["published"] or "",
        reverse=True
    )

    # Save results
    output_path = Path(__file__).parent.parent / settings["output_file"]
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_data = {
        "fetched_at": datetime.now().isoformat(),
        "total_articles": len(all_articles),
        "articles": all_articles
    }

    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)

    print(f"\nTotal articles fetched: {len(all_articles)}")
    print(f"Saved to: {output_path}")

    return output_data


if __name__ == "__main__":
    fetch_all_news()
