# AI Intern Pre-Hiring Take-Home Assignment

Solution repository covering Python data cleaning and NLP preprocessing, resilient public REST API integration, and written RAG/LLM safety analysis.

## Project Structure

```text
.
├── .gitignore
├── ANSWERS.md                  # Part 3: Prompt engineering, RAG chunking & AI safety answers
├── README.md                   # Setup, usage instructions, assumptions, and challenges
├── requirements.txt            # Python package dependencies
├── task1_nlp_cleaner.py        # Part 1: Ticket cleaning, tokenization, stop-word removal & stats
├── task2_api_client.py         # Part 2: JSONPlaceholder API client with logging & fallback
├── data/
│   ├── support_tickets.json    # Raw sample support ticket dataset
│   └── cleaned_tickets.json    # Generated cleaned and tokenized ticket output
└── tests/
    ├── test_task1_nlp_cleaner.py
    └── test_task2_api_client.py
```

## Environment Setup

Tested with **Python 3.12** inside a virtual environment.

1. **Clone the repository and enter the project directory**
   ```bash
   git clone <your-repo-url>
   cd <repo-folder>
   ```

2. **Create and activate a virtual environment**

   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

Run all commands from the **project root directory** with the virtual environment activated.

### Part 1: Ticket Cleaning & Basic NLP
```bash
python task1_nlp_cleaner.py
```
- Reads `data/support_tickets.json`.
- Deduplicates tickets by `ticket_id`, removes `None`/empty/whitespace-only queries, and strips HTML tags and extra spaces.
- Lowercases text, strips punctuation, tokenizes, removes stop words, and applies suffix-based stemming.
- Prints category counts and the Top 5 keywords, and writes tokenized records to `data/cleaned_tickets.json`.

Sample output:
```text
Valid tickets: 6
Tickets per category: {'IT': 3, 'HR': 2, 'Finance': 1}
Top 5 keywords:
  1. vpn (2)
  2. day (2)
  3. reset (1)
  4. password (1)
  5. urgent (1)
```

### Part 2: Public API Integration & Error Handling
```bash
python task2_api_client.py
```
- Sends a `GET` request to `https://jsonplaceholder.typicode.com/posts` with `timeout=10`.
- Extracts the first 5 posts and transforms each into `{doc_id, title, content, word_count}`.
- Logs timestamped `INFO`, `ERROR`, and `WARNING` messages.
- If a timeout, connection error, non-200 HTTP status, or unexpected JSON payload occurs, logs a warning and returns 2 mock fallback documents so downstream code keeps running.

### Part 3: Written Answers
- See [ANSWERS.md](ANSWERS.md) for responses covering Scenario A (prompt grounding & sampling parameters), Scenario B (RAG document chunking & overlap), and Scenario C (prompt injection guardrails).

### Running Unit Tests
```bash
python -m unittest discover -s tests -v
```
- Runs 11 unit tests covering Part 1 cleaning/NLP logic and mocked Part 2 happy-path and failure/fallback scenarios.

## Assumptions & Challenges

### Assumptions
- **Working directory:** Default file paths (`data/support_tickets.json`, `data/cleaned_tickets.json`) are relative to the project root, assuming scripts are run from there.
- **Deduplication rule:** Keeps the first occurrence for any repeated `ticket_id`. Records missing a `ticket_id` (`None`) are not treated as duplicates of one another.
- **Stop-word choices:** Negation terms such as `"cannot"` are intentionally excluded from `STOP_WORDS` so support-ticket intent is preserved.
- **Punctuation splitting:** Punctuation and hyphens (e.g., `Wi-Fi`, `full-time`) are replaced with spaces before `.split()`, preventing words separated by symbols from merging.

### Challenges & Design Trade-offs
- **HTML tags adjacent to text (`<br>Urgent!!`):** Deleting `<[^>]+>` directly could merge words if no space surrounded the tag. Replacing tags with a single space and collapsing whitespace via `" ".join(query.split())` avoids this cleanly.
- **Rule-based stemming edge cases:** Implemented lightweight suffix rules in `stem_word` without requiring external corpus downloads. Added guards for short words, `-ss`/`-us`/`-is` endings (keeping words like `access` intact), and sibilant `-es` vs. trailing `-s` (so `employees` stems to `employee`). Irregular forms (e.g., `went`, `running`) remain a known trade-off compared to full lemmatizers such as `nltk` or `spaCy`.
- **Core Python vs. `pandas`:** Used standard-library lists, dicts, and `Counter` because the dataset is semi-structured JSON with nested token lists and clean modular functions are straightforward to trace; `pandas` would be preferable for large tabular CSV/Parquet analytics.
- **Deterministic API failure testing:** Network outages and timeouts are hard to reproduce reliably on demand, so `unittest.mock.patch` is used in `tests/test_task2_api_client.py` alongside live endpoint runs to verify `Timeout`, `ConnectionError`, and `HTTPError` fallback behavior.
