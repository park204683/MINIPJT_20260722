"""SQLite-backed Streamlit chatbot using the OpenAI Responses API."""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "chat_history.db"
MODEL = os.getenv("OPENAI_MODEL", "gpt-5.6-luna")
SYSTEM_PROMPT = """당신은 친절하고 정확한 한국어 AI 어시스턴트입니다.
이전 대화 내용은 사용자의 맥락과 선호를 이해하는 데 활용하세요.
모르는 내용은 추측하지 말고, 필요한 경우 불확실성을 분명히 밝히세요."""

load_dotenv(BASE_DIR / ".env")


@contextmanager
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def load_messages() -> list[dict[str, str]]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT role, content FROM messages ORDER BY id ASC"
        ).fetchall()
    return [{"role": row["role"], "content": row["content"]} for row in rows]


def save_message(role: str, content: str) -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)", (role, content)
        )


def ask_openai(messages: list[dict[str, str]]) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(".env 파일에 OPENAI_API_KEY를 설정해 주세요.")

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=MODEL,
        input=[{"role": "developer", "content": SYSTEM_PROMPT}, *messages],
    )
    return response.output_text.strip() or "응답 내용을 생성하지 못했습니다. 다시 시도해 주세요."


st.set_page_config(page_title="기억하는 챗봇", page_icon="💬")
initialize_database()

st.title("💬 기억하는 챗봇")
st.caption("대화는 이 컴퓨터의 SQLite 데이터베이스에 저장되어 다음 실행에도 이어집니다.")

history = load_messages()
for message in history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("메시지를 입력하세요"):
    save_message("user", prompt)
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("답변을 작성하고 있어요..."):
            try:
                # Include the current user turn, saved immediately above, in the model context.
                answer = ask_openai([*history, {"role": "user", "content": prompt}])
                st.markdown(answer)
                save_message("assistant", answer)
            except Exception as error:
                st.error(f"응답을 가져오지 못했습니다: {error}")
