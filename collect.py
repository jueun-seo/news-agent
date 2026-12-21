'''
START => GN 데이터 수집
      => HN 데이터 수집   => 새로운글체크 => 번역 => 저장  => END
'''

from typing import TypedDict, Annotated
import operator

from langgraph.graph import START, END, StateGraph
import feedparser
from datetime import datetime

from database import SessionLocal
from sqlalchemy import select
from models import Article

from langchain_anthropic import ChatAnthropic
from config import settings

model = ChatAnthropic(model='claude-haiku-5-5', api_key=settings.ANTHROPIC_API_KEY)

class CollectState(TypedDict):
    fetched: Annotated[list[dict], operator.add]
    new_articles: list[dict] 
    saved_count: int

def read_feed(url, source):
    feed = feedparser.parse(url)
    articles = []
    for entry in feed.entries:
        articles.append({
            'source': source,
            'title': entry.title,
            'link': entry.link,
            'published': datetime(*entry.published_parsed[:6]),
            'summary': entry.summary
        })
    return articles

def fetch_geeknews(state: CollectState):
    return {'fetched': read_feed('https://feeds.feedburner.com/geeknews-feed', 'geeknews')}

def fetch_hn(state: CollectState):
    return {'fetched': read_feed('https://hnrss.org/newest', 'hn')}

def filter_new(state: CollectState):
    new_articles = []
    with SessionLocal() as db:
        for article in state['fetched']:
            found = db.scalar(select(Article).where(Article.link == article['link']))
            if not found:
                new_articles.append(article)
    return {'new_articles': new_articles}

def translate(state:CollectState):
    english = []
    for article in state['new_articles']:
        if article['source'] == 'hn':
            english.append(article)

    prompts = []
    for article in english:
        prompts.append(f'개발 뉴스 제목을 한국어로 변역해줘. 옮긴 제목만 답해. \n{article['title']}')
    
    answers = model.batch(prompts)

    for article, answer in zip(english, answers):
        article['title'] = answer.text
    return {'new_articles': state['new_articles']}


def save(state: CollectState):
    with SessionLocal() as db:
        for article in state['new_articles']:
            db.add(Article(**article))
        db.commit()
    return {'saved_count': len(state['new_articles'])}





builder = StateGraph(CollectState)
builder.add_node('fetch_geeknews', fetch_geeknews)
builder.add_node('fetch_hn', fetch_hn)
builder.add_node('filter_new', filter_new)
builder.add_node('translate', translate)
builder.add_node('save', save)

builder.add_edge(START, 'fetch_geeknews')
builder.add_edge(START, 'fetch_hn')
builder.add_edge('fetch_geeknews', 'filter_new')
builder.add_edge('fetch_hn', 'filter_new')
builder.add_edge('filter_new', 'translate')
builder.add_edge('translate', 'save')
builder.add_edge('save', END)
graph = builder.compile()

if __name__ == '__main__':
    result = graph.invoke({})
    print('저장', result['saved_count'], '건')




# import feedparser

# from database import SessionLocal
# from models import Article

# from datetime import datetime
# from sqlalchemy import select

# def collect_geeknews():
#     feed = feedparser.parse('https://feeds.feedburner.com/geeknews-feed')
#     with SessionLocal() as db:
#         new_count = 0
#         for entry in feed.entries:

#             found = db.scalar(select(Article).where(Article.link == entry.link))

#             if found:
#                 continue

#             article = Article(
#                 source='geeknews',
#                 title=entry.title,
#                 link=entry.link,
#                 published=datetime.fromisoformat(entry.published),
#                 summary=entry.summary
#             )
#             db.add(article)
#             new_count += 1
#         db.commit()
#     print('긱뉴스 저장완료', new_count, ' / ', len(feed.entries))

# def collect_hn():
#     feed = feedparser.parse('https://hnrss.org/newest')
#     with SessionLocal() as db:
#         new_count = 0
#         for entry in feed.entries:

#             found = db.scalar(select(Article).where(Article.link == entry.link))

#             if found:
#                 continue

#             article = Article(
#                 source='hn',
#                 title=entry.title,
#                 link=entry.link,
#                 published=datetime(*entry.published_parsed[:6]),
#                 summary=entry.summary
#             )
#             db.add(article)
#             new_count += 1
#         db.commit()
#     print('HN 저장완료', new_count, ' / ', len(feed.entries))



# collect_geeknews()
# collect_hn()


