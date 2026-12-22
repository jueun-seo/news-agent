from typing import TypedDict
from langgraph.graph import START, END, StateGraph

from collect import graph as collect_graph
from agent import briefing_graph
from config import settings 

from langgraph.runtime import Runtime
import httpx

class MorningState(TypedDict):
    saved_count: int
    briefing: str

def collect(state: MorningState):
    result = collect_graph.invoke({})
    print('데이터수집: ', result['saved_count'], '건')
    return {'saved_count': result['saved_count']}

def brief(state: MorningState, runtime: Runtime):
    item = runtime.store.get(('users', ), 'me')
    result = briefing_graph.invoke({'interests': item.value['interests']})
    return {'briefing': result['briefing']}

def notify(state: MorningState):
    briefing = state['briefing']
    if not settings.DISCORD_WEBHOOK_URL:
        print('DISCORD_WEBHOOK_URL이 없어 알림을 건너뜀')
        return {}

    for start in range(0, len(briefing), 2000):
        chunk = briefing[start : start + 2000]
        response = httpx.post(settings.DISCORD_WEBHOOK_URL, json={'content': chunk})
        print('디스코드 응답: ', response.status_code)
    return {}

builder = StateGraph(MorningState)
builder.add_node('collect', collect)
builder.add_node('brief', brief)
builder.add_node('notify', notify)

builder.add_edge(START, 'collect')
builder.add_edge('collect', 'brief')
builder.add_edge('brief', 'notify')
builder.add_edge('notify', END)

graph = builder.compile()
