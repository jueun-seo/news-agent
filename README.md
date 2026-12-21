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