"""Part 2: Public API Integration & Error Handling using JSONPlaceholder."""

import json
import logging
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)

API_URL = "https://jsonplaceholder.typicode.com/posts"

FALLBACK_DOCUMENTS = [
    {
        "doc_id": 1,
        "title": "Fallback Document 1: Offline API Placeholder",
        "content": "This is a local fallback document returned when the remote API is unreachable.",
        "word_count": 13,
    },
    {
        "doc_id": 2,
        "title": "Fallback Document 2: Service Unavailable",
        "content": "Downstream processing can continue safely using cached or mock records.",
        "word_count": 10,
    },
]


def transform_post(post):
    """Convert a raw API post dictionary into a clean document record."""
    clean_body = " ".join(post["body"].split())
    return {
        "doc_id": post["id"],
        "title": post["title"].strip(),
        "content": clean_body,
        "word_count": len(clean_body.split()),
    }


def fetch_posts(url=API_URL, timeout=10, limit=5):
    """Fetch and transform posts from the API, returning 2 fallback docs on error."""
    logging.info(f"Sending GET request to {url} (timeout={timeout}s)")

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        posts = response.json()

        if not isinstance(posts, list):
            raise ValueError("API did not return a list of posts.")

        documents = []
        for post in posts[:limit]:
            documents.append(transform_post(post))

        logging.info(f"Fetched {len(documents)} documents successfully.")
        return documents

    except requests.exceptions.Timeout:
        logging.error(f"Request timed out after {timeout}s.")
    except requests.exceptions.ConnectionError:
        logging.error("Could not connect to the API (network or DNS issue).")
    except requests.exceptions.HTTPError as err:
        logging.error(f"API returned a bad HTTP status: {err}")
    except (requests.exceptions.RequestException, ValueError, KeyError, TypeError) as err:
        logging.error(f"Unexpected API or data error: {err}")

    logging.warning("Returning fallback documents so the pipeline keeps running.")
    return [doc.copy() for doc in FALLBACK_DOCUMENTS]


if __name__ == "__main__":
    docs = fetch_posts()
    print(json.dumps(docs, indent=2))
