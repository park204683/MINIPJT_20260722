# 기억하는 Streamlit 챗봇

SQLite에 채팅 이력을 저장하므로 앱을 종료하고 다시 실행해도 이전 대화를 바탕으로 대화를 이어갑니다.

## 공통 준비

1. `.env.example` 파일을 복사하여 파일 이름을 `.env`로 바꿉니다.
2. `.env`의 `OPENAI_API_KEY`에 본인의 OpenAI API 키를 입력합니다.

## Windows 실행

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-windows.txt
streamlit run app.py
```

`requirements.txt`도 Windows용 목록을 가리키므로 `pip install -r requirements.txt`를 사용해도 됩니다.

## macOS 실행

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-macos.txt
streamlit run app.py
```

## 의존성 파일 구조

- `requirements-common.txt`: 두 운영체제에 공통인 패키지
- `requirements-windows.txt`: Windows 설치 진입점
- `requirements-macos.txt`: macOS 설치 진입점

대화 이력은 프로젝트 폴더의 `chat_history.db`에 저장됩니다. 이 파일을 유지하면 다음 실행에도 대화가 이어집니다.

기본 모델은 비용 효율적인 `gpt-5.6-luna`이며, 필요하다면 `.env`의 `OPENAI_MODEL` 값을 변경할 수 있습니다.
