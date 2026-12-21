'''
START => GN 데이터 수집
      => HN 데이터 수집   => 새로운글체크 => 번역 => 저장  => END
'''

from typing import TypedDict, Annotated
import operator

class CollectState(TypedDict):
    fetched: Annotated[list[dict], operator.add]
    new_articles: list[dict] 
    saved_count: int

def read_feed():
    pass

def fetch_geeknews():
    pass

def fetch_hn():
    pass

def filter_new():
    pass

def save():
    pass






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


