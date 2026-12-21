from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from config import settings
from langchain.tools import tool
from database import SessionLocal
from models import Article
from sqlalchemy import select

model = ChatAnthropic(model='claude-haiku-5-5', api_key=settings.ANTHROPIC_API_KEY)

@tool
def recent_articles(count: int = 10, source: str = ''):
    """
    최근 글을 count개 가져온다. 제목, 링크, 날짜, 요약정보를 리턴
    source는 geeknews, hn (비우면 모두)
    """
    with SessionLocal() as db:
        stmt = select(Article)
        if source:
            stmt = stmt.where(Article.source == source)
        stmt = stmt.order_by(Article.published.desc()).limit(count)
        articles = db.scalars(stmt).all()

        items = []
        for article in articles:
            items.append({
                'title': article.title,
                'link': article.link,
                'published': str(article.published),
                'summary': article.summary
            })
        return items


@tool
def search_articles(keyword: str):
    """
    제목, 요약에 keyword가 들어간 글을 찾는다. 제목, 링크, 날짜, 요약 정보를 리턴
    """
    with SessionLocal() as db:
        stmt = select(Article).where(
            Article.title.icontains(keyword) | Article.summary.icontains(keyword)
        )
        articles = db.scalars(stmt).all()

        items = []
        for article in articles:
            items.append({
                'title': article.title,
                'link': article.link,
                'published': str(article.published),
                'summary': article.summary
            })

        return items


SYSTEM_PROMPT = '''
너는 개발 소식 비서야. 짧게 한국어로 답해줘

- 소식을 물어보면 도구로 찾은 글만 답하고, 글마다 링크 붙여줘
- 찾은 글이 없으면 없다고 말해줘
'''

agent = create_agent(
    model,
    tools =[recent_articles, search_articles],
    system_prompt=SYSTEM_PROMPT
)