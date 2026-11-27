"""Part 1: Python Data Cleaning & Basic NLP for internal helpdesk tickets."""

from collections import Counter
import json
import os
import re

STOP_WORDS = {
    "a", "after", "an", "and", "are", "as", "at", "be", "before", "been",
    "being", "by", "can", "could", "did", "do", "does", "for", "from",
    "how", "i", "in", "into", "is", "it", "its", "many", "me", "my",
    "of", "on", "or", "our", "should", "that", "the", "these", "this",
    "those", "to", "was", "we", "were", "what", "when", "where", "which",
    "who", "why", "will", "with", "would", "you", "your",
}


def load_tickets(file_path="data/support_tickets.json"):
    """Load raw support tickets from a JSON file."""
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def clean_tickets(tickets):
    """Remove duplicate IDs, drop invalid queries, and strip HTML and extra spaces."""
    seen_ids = set()
    cleaned = []

    for ticket in tickets:
        # 1. Skip duplicate ticket IDs (keep the first occurrence)
        ticket_id = ticket.get("ticket_id")
        if ticket_id is not None:
            if ticket_id in seen_ids:
                continue
            seen_ids.add(ticket_id)

        # 2. Skip missing or non-text queries (like null)
        query = ticket.get("query")
        if not isinstance(query, str):
            continue

        # 3. Strip HTML tags and collapse extra spaces
        query = re.sub(r"<[^>]+>", " ", query)
        query = " ".join(query.split())

        # 4. Skip queries that are empty after cleaning
        if not query:
            continue

        # 5. Save a clean copy without modifying the original dict
        new_ticket = ticket.copy()
        new_ticket["query"] = query
        cleaned.append(new_ticket)

    return cleaned


def stem_word(word):
    """Apply simple English suffix rules to normalize word endings."""
    # Leave short words and numbers untouched
    if len(word) <= 3 or word.isdigit():
        return word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("ing") and len(word) > 5:
        return word[:-3]
    if word.endswith("ed") and len(word) > 4:
        return word[:-2]
    if word.endswith("es") and len(word) > 4 and word[:-2].endswith(("s", "x", "z", "ch", "sh")):
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def preprocess_text(text):
    """Lowercase text, strip punctuation, tokenize, remove stop words, and stem."""
    if not isinstance(text, str):
        return []

    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    words = text.split()

    tokens = []
    for word in words:
        if word not in STOP_WORDS:
            tokens.append(stem_word(word))

    return tokens


def analyze_tickets(cleaned_tickets, output_path="data/cleaned_tickets.json"):
    """Count categories and top 5 keywords, print summary, and save tokenized JSON."""
    category_counts = Counter()
    keyword_counts = Counter()
    results = []

    for ticket in cleaned_tickets:
        category = ticket.get("category", "Unknown")
        category_counts[category] += 1

        tokens = preprocess_text(ticket.get("query", ""))
        keyword_counts.update(tokens)

        record = ticket.copy()
        record["tokens"] = tokens
        results.append(record)

    top_5 = keyword_counts.most_common(5)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)

    print(f"Valid tickets: {len(cleaned_tickets)}")
    print(f"Tickets per category: {dict(category_counts)}")
    print("Top 5 keywords:")
    for rank, (word, count) in enumerate(top_5, start=1):
        print(f"  {rank}. {word} ({count})")

    return results


if __name__ == "__main__":
    raw_tickets = load_tickets()
    cleaned = clean_tickets(raw_tickets)
    analyze_tickets(cleaned)
