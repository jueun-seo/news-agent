import asyncio
import sys
from langgraph_sdk import get_client

async def main():
    client =get_client(url='http://localhost:2024')

    if sys.argv[1] == 'add':
        cron = await client.crons.create('morning', schedule=sys.argv[2])

    if sys.argv[1] == 'list':
        for cron in await client.crons.search():
            print(cron['cron_id'], cron['schedule'], cron['next_run_date'])

    if sys.argv[1] == 'clear':
        for cron in await client.crons.search():
            await client.crons.delete(cron['cron_id'])
            
asyncio.run(main())