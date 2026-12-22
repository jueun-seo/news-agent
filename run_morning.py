import asyncio

from langgraph_sdk import get_client

async def main():
    client = get_client(url='http://localhost:2024')
    result = await client.runs.wait(None, 'morning', input={})
    print(result.get('briefing'))
asyncio.run(main())