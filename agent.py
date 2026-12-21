from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic

from config import settings

model = ChatAnthropic(model='claude-haiku-5-5', api_key=settings.ANTHROPIC_API_KEY)




agent = create_agent(
    model,
    tools =[],
    system_prompt=''
)