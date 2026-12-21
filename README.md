# news-agent

- setting (윈도우 사용자만)
```
setx PYTHONUTF8 1
```

- uv add
```bash
uv add "langgraph-cli[inmem]" langchain langchain-anthropic feedparser sqlalchemy "psycopg[binary]" alembic pydantic-settings colorama
```

- alembic
```
uv run alembic init alembic
```

- 마이그레이션
```
uv run alembic revision --autogenerate --rev-id 0001 -m "articles 테이블생성"
uv run alembic upgrade head
```

- langgraph server
```
uv run langgraph dev --no-reload
```

- agentchat 연결
```
https://agentchat.vercel.app/ 사이트에서 연결
```