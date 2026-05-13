# NL2SQL Chatbot

A conversational chatbot that translates plain-English questions into SQL queries and runs them live against a SQLite database — powered by Claude (Anthropic) and Streamlit.

## Features

- **Natural language → SQL** via Claude claude-sonnet-4-20250514
- **Multi-turn conversation** — follow-up questions retain full context
- **Auto schema detection** — reads your database structure automatically
- **Natural language answers** — results explained in plain English, not just raw tables
- **Expandable SQL & raw data** — see exactly what query ran and what it returned
- **Safe by default** — only SELECT queries are permitted

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/YOUR_USERNAME/nl2sql-chatbot.git
cd nl2sql-chatbot
pip install -r requirements.txt
```

### 2. Add your API key

```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

Get a key at [console.anthropic.com](https://console.anthropic.com).

### 3. Create a sample database (optional)

```bash
python seed_db.py
```

This creates `database.db` with customers, products, and orders tables.

### 4. Run the app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

### 5. Connect your database

In the sidebar, enter the path to your SQLite `.db` file and click **Connect**.

## Project Structure

```
nl2sql-chatbot/
├── app.py          # Main Streamlit application
├── seed_db.py      # Script to create a sample SQLite database
├── requirements.txt
├── .env.example
└── .gitignore
```

## Example Questions

Once connected to the sample database:

- *How many customers do we have per country?*
- *What are the top 3 best-selling products?*
- *Show me all orders placed in April 2024*
- *Which customer has spent the most money?*
- *How does electronics revenue compare to furniture?*

## Using Your Own Database

Point the app at any existing SQLite `.db` file. The app reads the schema automatically from `sqlite_master` — no manual setup needed.

## Extending to MySQL / PostgreSQL

Replace the `get_connection`, `get_schema`, and `run_query` functions in `app.py` with your preferred database driver (e.g. `mysql-connector-python`, `psycopg2`). The LLM chains require no changes.

## Environment Variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Your Anthropic API key (required) |

## License

MIT
