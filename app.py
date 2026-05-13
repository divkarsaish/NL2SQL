import os
import sqlite3
import anthropic
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Anthropic client ────────────────────────────────────────────────────────
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-20250514"


# ── Database helpers ─────────────────────────────────────────────────────────
def get_connection(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def get_schema(db_path: str) -> str:
    conn = get_connection(db_path)
    cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    schema_parts = []
    for table in tables:
        cur = conn.execute(f"SELECT sql FROM sqlite_master WHERE name=?", (table,))
        ddl = cur.fetchone()[0]
        schema_parts.append(ddl)
    conn.close()
    return "\n\n".join(schema_parts)


def run_query(db_path: str, sql: str) -> list[dict]:
    conn = get_connection(db_path)
    try:
        cur = conn.execute(sql)
        rows = [dict(r) for r in cur.fetchall()]
        return rows
    finally:
        conn.close()


# ── SQL generation ───────────────────────────────────────────────────────────
def generate_sql(question: str, schema: str, chat_history: list[dict]) -> str:
    history_text = ""
    for msg in chat_history[-6:]:          # last 3 turns for context
        role = "User" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content']}\n"

    system = f"""You are an expert SQLite SQL generator.
Given the database schema and the conversation history, write a single valid SQLite SELECT query that answers the user's question.

SCHEMA:
{schema}

Rules:
- Output ONLY the raw SQL query, nothing else — no backticks, no explanation, no markdown.
- Use only SELECT statements. Never use INSERT, UPDATE, DELETE, DROP, CREATE, ALTER.
- Use correct SQLite syntax (e.g. strftime for dates, not DATE_FORMAT).
- If the question cannot be answered from the schema, output: CANNOT_ANSWER
"""

    messages = []
    if history_text:
        messages.append({"role": "user", "content": f"Conversation so far:\n{history_text}"})
        messages.append({"role": "assistant", "content": "Understood. I'll take that into account."})
    messages.append({"role": "user", "content": question})

    response = client.messages.create(
        model=MODEL,
        max_tokens=512,
        system=system,
        messages=messages,
    )
    return response.content[0].text.strip()


# ── Natural language response ────────────────────────────────────────────────
def generate_answer(
    question: str,
    sql: str,
    rows: list[dict],
    schema: str,
    chat_history: list[dict],
) -> str:
    history_text = ""
    for msg in chat_history[-6:]:
        role = "User" if msg["role"] == "user" else "Assistant"
        history_text += f"{role}: {msg['content']}\n"

    rows_preview = str(rows[:50])          # cap to avoid huge prompts

    system = f"""You are a friendly data analyst assistant.
Given the schema, the SQL query that was run, and its results, write a clear natural language answer to the user's question.
Keep answers concise. If the result is a table, summarise the key insights. Use bullet points for lists.

SCHEMA:
{schema}
"""

    user_content = f"""Conversation history:
{history_text}

User question: {question}

SQL executed:
{sql}

Query results:
{rows_preview}

Write a natural language answer to the user's question based on the results above."""

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=system,
        messages=[{"role": "user", "content": user_content}],
    )
    return response.content[0].text.strip()


# ── Streamlit UI ─────────────────────────────────────────────────────────────
def init_session():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "db_path" not in st.session_state:
        st.session_state.db_path = None
    if "schema" not in st.session_state:
        st.session_state.schema = None


def render_sidebar():
    with st.sidebar:
        st.header("Database Connection")
        st.caption("Point to any SQLite `.db` file on your machine.")

        db_path = st.text_input(
            "SQLite file path",
            value=st.session_state.get("db_path_input", "database.db"),
            key="db_path_input",
            placeholder="/absolute/path/to/your.db",
        )

        if st.button("Connect", use_container_width=True):
            if not os.path.exists(db_path):
                st.error(f"File not found: `{db_path}`")
            else:
                try:
                    schema = get_schema(db_path)
                    st.session_state.db_path = db_path
                    st.session_state.schema = schema
                    st.session_state.chat_history = []
                    st.success("Connected!")
                except Exception as e:
                    st.error(f"Connection failed: {e}")

        if st.session_state.schema:
            with st.expander("View schema", expanded=False):
                st.code(st.session_state.schema, language="sql")

        st.divider()
        st.caption("Model: claude-sonnet-4-20250514")
        if st.button("Clear chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()


def render_chat():
    st.title("NL → SQL Chatbot")
    st.caption("Ask questions in plain English. Claude converts them to SQL and explains the results.")

    if not st.session_state.db_path:
        st.info("Connect to a SQLite database using the sidebar to get started.")
        return

    # Display history
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sql" in msg:
                with st.expander("SQL query", expanded=False):
                    st.code(msg["sql"], language="sql")
            if "rows" in msg and msg["rows"]:
                with st.expander(f"Raw results ({len(msg['rows'])} rows)", expanded=False):
                    st.dataframe(msg["rows"], use_container_width=True)

    # Input
    question = st.chat_input("Ask anything about your data…")
    if not question:
        return

    # Show user message
    st.session_state.chat_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Generating SQL…"):
            sql = generate_sql(
                question,
                st.session_state.schema,
                st.session_state.chat_history,
            )

        if sql == "CANNOT_ANSWER":
            answer = "I couldn't find relevant tables in your schema to answer that question. Could you rephrase or check the schema?"
            st.markdown(answer)
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            return

        with st.expander("SQL query", expanded=True):
            st.code(sql, language="sql")

        try:
            with st.spinner("Running query…"):
                rows = run_query(st.session_state.db_path, sql)
        except Exception as e:
            error_msg = f"Query failed: `{e}`"
            st.error(error_msg)
            st.session_state.chat_history.append({"role": "assistant", "content": error_msg, "sql": sql})
            return

        if rows:
            with st.expander(f"Raw results ({len(rows)} rows)", expanded=False):
                st.dataframe(rows, use_container_width=True)

        with st.spinner("Interpreting results…"):
            answer = generate_answer(
                question,
                sql,
                rows,
                st.session_state.schema,
                st.session_state.chat_history,
            )

        st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
            "sql": sql,
            "rows": rows,
        })


def main():
    st.set_page_config(
        page_title="NL2SQL Chatbot",
        page_icon="🗄️",
        layout="wide",
    )
    init_session()
    render_sidebar()
    render_chat()


if __name__ == "__main__":
    main()
