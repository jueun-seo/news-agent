import feedparser

feed = feedparser.parse('https://feeds.feedburner.com/geeknews-feed')
print(len(feed.entries))

entry = feed.entries[0]
print(entry.title)
print(entry.link)
print(entry.updated)
print(entry.summary[:100])