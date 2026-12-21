# news-agent

긱뉴스(GeekNews)와 Hacker News(HN)의 새 글을 모아 DB에 저장하고, 채팅으로 물어보면 AI가 찾아서 알려주는 **개발 소식 비서**입니다.

## 전체 흐름

```
뉴스 사이트(RSS) → collect.py(수집) → PostgreSQL DB → agent.py(AI가 DB 검색) → agentchat(채팅 화면)
```

> RSS = 사이트가 "새 글 목록"을 프로그램이 읽기 좋게 내보내는 주소

## 파일별 역할

| 파일 | 역할 |
|---|---|
| `config.py` | `.env` 값 읽기 |
| `database.py` | DB 연결 |
| `models.py` | `articles` 테이블 모양 |
| `alembic/` | DB 테이블 만들고 바꾸는 기록(마이그레이션) |
| `collect.py` | 글 수집 (**작업 중**, 아래 참고) |
| `agent.py` | AI 에이전트 + 검색 도구 2개 (`recent_articles`, `search_articles`) |
| `langgraph.json` | 서버에 에이전트를 `news` 이름으로 등록 |
| `compose.yaml` | DB(PostgreSQL)를 Docker로 실행하는 설정 |
| `look.py` | RSS 구조를 눈으로 확인해 보는 실험용 파일 |

## 사전 준비

- Python 3.12 이상
- [uv](https://docs.astral.sh/uv/) (파이썬 패키지 관리 도구)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (프로그램을 상자(컨테이너)에 담아 실행해 주는 도구)
- Anthropic API 키
- (윈도우 사용자만) 한글 깨짐 방지 설정 후 **터미널을 껐다 켜야 적용됩니다**
  ```
  setx PYTHONUTF8 1
  ```

## 실행 순서

### 1. 패키지 설치

```bash
uv sync
```

> `uv sync` = `pyproject.toml`에 적힌 목록대로 설치. (처음 프로젝트를 만들 때만 아래 `uv add`를 썼습니다.)

<details>
<summary>처음 만들 때 사용한 명령 (따라 할 필요 없음)</summary>

```bash
uv add "langgraph-cli[inmem]" langchain langchain-anthropic feedparser sqlalchemy "psycopg[binary]" alembic pydantic-settings colorama
uv run alembic init alembic
```

`alembic init`은 이미 끝났습니다. 대신 `alembic/env.py`를 직접 고쳤습니다.
- `sqlalchemy.url`에 `settings.DB_URL` 연결
- `target_metadata = Base.metadata` 지정
</details>

### 2. DB 켜기

```bash
docker compose up -d
```

> 포트는 **5435**입니다 (`compose.yaml` 기준). 계정/비밀번호는 `postgres` / `postgres`, DB 이름은 `news`.

### 3. `.env` 만들기

`.env.example`을 복사해서 `.env`를 만들고 값을 채웁니다. (`.env`는 비밀 정보라 git에 올라가지 않습니다.)

```
DB_URL=postgresql+psycopg://postgres:postgres@localhost:5435/news
ANTHROPIC_API_KEY=발급받은_키
```

> 주의: 주소에 `psycopg`가 들어가야 하고, 포트는 5432가 아니라 5435입니다.

### 4. 테이블 만들기 (마이그레이션)

> 마이그레이션 = DB 테이블 구조를 코드로 기록해서 만들고 바꾸는 것

```bash
uv run alembic upgrade head
```

<details>
<summary>모델(models.py)을 바꿨을 때만</summary>

```bash
uv run alembic revision --autogenerate --rev-id 0002 -m "설명"
uv run alembic upgrade head
```

(처음 `articles` 테이블은 `--rev-id 0001`로 만들었습니다.)
</details>

### 5. 데이터 수집

> **작업 중입니다.** `collect.py`를 LangGraph 구조로 바꾸는 중이라 지금은 실행해도 글이 저장되지 않습니다.

만들 흐름:

```
START → 긱뉴스 수집
      → HN 수집  → 새 글 체크 → 번역 → 저장 → END
```

완성되면 실행 명령을 여기에 추가합니다. (예: `uv run python collect.py`)

### 6. 에이전트 서버 실행

```bash
uv run langgraph dev --no-reload
```

> 서버가 `http://localhost:2024`에서 켜집니다.

### 7. agentchat 연결

<https://agentchat.vercel.app/> 에 접속해서 아래 값을 입력합니다.

- Deployment URL: `http://localhost:2024`
- Graph ID: `news` (`langgraph.json`에 적은 이름)

연결되면 "최근 HN 글 5개 알려줘", "AI 관련 글 찾아줘"처럼 물어볼 수 있습니다.
