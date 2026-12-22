from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from config import settings
from langchain.tools import tool, ToolRuntime
from database import SessionLocal
from models import Article
from sqlalchemy import select
import trafilatura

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


@tool
def read_article(link: str):
    """
    link의 원문을 읽어서 본문에 해당하는 글을 리턴
    """
    html = trafilatura.fetch_url(link)
    if html is None:
        return '원문을 받을수 없습니다.'

    text = trafilatura.extract(html)
    if text is None:
        return '본문이 없습니다.'

    return text


READER_PROMPT = '''
너는 개발 아티클 요약 담당이야. 받은 주소의 원문을 read_article로 읽고 한국어로 요약해.
- 무엇인지, 왜 나왔는지, 핵심내용을 다섯줄 안으로 요약.
- 원문을 못읽은 경우는 못읽었다고만 답해.
'''

reader = create_agent(model, tools=[read_article], system_prompt=READER_PROMPT)

@tool
def summarize_article(link: str):
    """
    link의 원문을 요약담당이 읽고 한국어로 요약해준다.
    """
    result = reader.invoke({'messages': [{'role': 'user', 'content': link}]})
    return result['messages'][-1].text

@tool
def save_interests(interests: list[str], runtime: ToolRuntime):
    """
    내 관심 기술 목록을 저장한다. 예) ['AI', 'python', ...]
    """
    runtime.store.put(('users', ), 'me', {'interests': interests})

@tool
def get_interests(runtime: ToolRuntime):
    """
    저장해둔 관심 기술 목록을 가져온다.
    """
    item = runtime.store.get(('users',), 'me')
    if item is None:
        return '저장된 관심 기술이 없습니다.'
    return item.value['interests']


SYSTEM_PROMPT = '''
너는 개발 소식 비서야. 짧게 한국어로 답해줘

- 소식을 물어보면 도구로 찾은 글만 답하고, 글마다 링크 붙여줘
- 찾은 글이 없으면 없다고 말해줘
- 사용자가 관심 기술을 말하면 save_interests로 저장 / 관심글을 물어보면 get_interests로 확인.
'''

agent = create_agent(
    model,
    tools =[
        recent_articles, 
        search_articles, 
        summarize_article,
        save_interests,
        get_interests    
    ],
    system_prompt=SYSTEM_PROMPT
)