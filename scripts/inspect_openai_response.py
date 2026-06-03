import os
import sys
import json

sys.path.insert(0, os.path.abspath('.'))

from app.llm.openai_client import OpenAIClient

client = OpenAIClient()

resp = client.client.chat.completions.create(
    model='gpt-4.1-mini',
    messages=[
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'Say hello.'},
    ],
    timeout=60,
)

print('---REPR---')
print(repr(resp))

print('\n---DIR---')
print([n for n in dir(resp) if not n.startswith('_')])

choices = getattr(resp, 'choices', None)
print('\n---CHOICES TYPE---')
print(type(choices))
print('\n---CHOICES LEN---')
print(len(choices) if choices is not None else None)

if choices:
    c0 = choices[0]
    print('\n---CHOICE0 REPR---')
    print(repr(c0))
    print('\n---CHOICE0 DIR---')
    print([n for n in dir(c0) if not n.startswith('_')])
    message = getattr(c0, 'message', None)
    print('\n---MESSAGE ATTR---')
    print(message)
    print('\n---MESSAGE TYPE---')
    print(type(message))
    try:
        print('\n---MESSAGE TO_DICT---')
        print(message.to_dict())
    except Exception as e:
        print('message.to_dict failed', e)

try:
    print('\n---RESP TO_DICT---')
    print(resp.to_dict())
except Exception as e:
    print('resp.to_dict failed', e)

try:
    import pprint
    pprint.pprint(json.loads(json.dumps(resp.to_dict(), default=str)))
except Exception:
    pass
