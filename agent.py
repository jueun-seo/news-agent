from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from config import settings
from langchain.tools import tool, ToolRuntime
from database import SessionLocal
from models import Article
from sqlalchemy import select
import trafilatura

from typing import TypedDict
from langgraph.graph import START, END, StateGraph
from pydantic import BaseModel, Field

from langgraph.types import Send
import operator 
from typing import Annotated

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





class Picked(BaseModel):
    links: list[str] = Field(description='관심 기술에 맞는 글의 link 목록')

picker = model.with_structured_output(Picked)

class BriefingState(TypedDict):
    interests: list[str]
    articles: list[str]
    summaries: Annotated[list[str], operator.add]
    briefing: str

class ArticleState(TypeDict):
    article: dict
    
def pick(state: BriefingState):
    with SessionLocal() as db:
        stmt = select(Article).order_by(Article.published.desc()).limit(50)
        articles = db.scalars(stmt).all()

    article_list = ''

    for article in articles:
        article_list += f'{article.source} | {article.link} | {article.title}\n'

    prompt = f'''
    관심기술 : {state['interests']}

    글 목록 (출처 | link | 제목):
    {article_list}
    사용자의 관심 기술에 맞는 글을 geeknews와 hn에서 각각 세개까지 골라줘.
    '''

    result = picker.invoke(prompt)

    picked = []
    for article in articles:
        if article.link in result.links:
            picked.append({
                'source': article.source,
                'title': article.title,
                'link': article.link,
                'summary': article.summary
            })

    return {'articles': picked}


def summarize_all(state: BriefingState):
    summaries = []

    for article in state['articles']:
        if article['source'] == 'geeknews':
            summary = article['summary']
        else:
            summary = summarize_article.invoke({'link': article['link']})
        
        summaries.append(f'{article['title']}\n{article['link']}\n{summary}')

    return {'summaries': summaries}

def summarize_one():
    article = state['article']
    if article['source'] == 'geeknews':
        summary = article['summary']
    else:
        summary = summarize_article.invoke({'link': article['link']})
    return {'summaries': [f'{article['title']}\n{article['link']}\n{summary}']}

def to_each_article(state: BriefingState):
    sends = [Send(1), Send(2), Send(3)....]

    for article in state['articles']:
        sends.append(Send('summarize_one', {'article': article}))

    return sends 

def write_briefing(state: BriefingState):
    prompt = f'''
    아래의 글 요약된 내용을 바탕으로 오늘의 개발 소식 브리핑을 쓴다.
    글마다 제목 한줄, 요약 두줄, 링크

    {'\n'.join(state['summaries'])}
    '''
    answer = model.invoke(prompt)
    return {'briefing': answer.text}

builder = StateGraph(BriefingState)
builder.add_node('pick', pick)
builder.add_node('summarize_all', summarize_all)
builder.add_node('write_briefing', write_briefing)

builder.add_edge(START, 'pick')
builder.add_edge('pick', 'summarize_all')

builder.add_edge('summarize_all', 'write_briefing')
builder.add_conditional_edges('pick', to_each_article, ['summarize_one'])

builder.add_edge('write_briefing', END)
briefing_graph = builder.compile()


@tool
def make_briefing(runtime: ToolRuntime):
    """
    내 관심 기술목록에 맞는 최근 글을 골라 요약한 오늘의 브리핑을 만드는 기능
    """
    item = runtime.store.get(('users', ), 'me')
    if item is None:
        return '저장된 관심 기술목록이 없다. 관심기술을 알려달라고 물어봐'

    result = briefing_graph.invoke({'interests': item.value['interests']})
    return result['briefing']


SYSTEM_PROMPT = '''
너는 개발 소식 비서야. 짧게 한국어로 답해줘

- 소식을 물어보면 도구로 찾은 글만 답하고, 글마다 링크 붙여줘
- 찾은 글이 없으면 없다고 말해줘
- 사용자가 관심 기술을 말하면 save_interests로 저장 / 관심글을 물어보면 get_interests로 확인.
- 브리핑을 부탁받으면 make_briefing을 사용해서 받은 브리핑을 리턴
'''

agent = create_agent(
    model,
    tools =[
        recent_articles, 
        search_articles, 
        summarize_article,
        save_interests,
        get_interests,
        make_briefing,    
    ],
    system_prompt=SYSTEM_PROMPT
)