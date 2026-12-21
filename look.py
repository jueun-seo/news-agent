# import feedparser

# feed = feedparser.parse('https://feeds.feedburner.com/geeknews-feed')
# print(len(feed.entries))

# entry = feed.entries[0]
# print(entry.title)
# print(entry.link)
# print(entry.updated)
# print(entry.summary[:100])

# uv add trafilatura

import trafilatura

html = trafilatura.fetch_url('https://news.hada.io/topic?id=39392')
text = trafilatura.extract(html)
print(text[:200])