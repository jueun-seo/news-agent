import asyncio
import sys
import time

from langgraph_sdk import get_client


def text_of(content):
    if isinstance(content, str):
        return content
    texts = []
    for block in content:
        if block.get('type') == 'text':
            texts.append(block['text'])
    return ''.join(texts)


async def main():
    client = get_client(url='http://localhost:2024')
    thread = await client.threads.create()
    seen = 0
    total = 0
    for question in sys.argv[1:]:
        start = time.time()
        result = await client.runs.wait(
            thread['thread_id'], 'news',
            input={'messages': [{'role': 'user', 'content': question}]},
        )
        seconds = time.time() - start
        new_messages = result['messages'][seen:]
        seen = len(result['messages'])

        calls = []
        tool_sizes = []
        tokens = []
        for message in new_messages:
            for call in message.get('tool_calls') or []:
                calls.append(call['name'])
            if message['type'] == 'tool':
                tool_sizes.append(len(text_of(message['content'])))
            if message['type'] == 'ai':
                tokens.append(message['usage_metadata']['input_tokens'])
        total = total + sum(tokens)

        print('질문:', question)
        print('도구:', calls, '| 도구 결과 글자 수:', tool_sizes)
        print('입력 토큰:', tokens, '| 시간:', round(seconds, 1), '초')
        print('답:', text_of(result['messages'][-1]['content'])[:200])
        print()
    print('입력 토큰 합계:', total)


asyncio.run(main())