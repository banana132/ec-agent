import os
from openai import OpenAI
os.environ['OPENAI_API_KEY'] = "d937i7e8qgOHbFUcWlqmYC7K@4616"
client = OpenAI(base_url="http://v2.open.venus.oa.com/llmproxy")
response = client.chat.completions.create(
  model="glm-4.7",
  temperature=1.0,
  top_p=0.95,
  messages=[
    {"role": "user", "content": "你好！你是谁啊"}
  ]
)
