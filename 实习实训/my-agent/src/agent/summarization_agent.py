import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langchain_openai import ChatOpenAI

load_dotenv()

model = ChatOpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    model=os.getenv("OPENAI_MODEL"),
    temperature=0.7,
)

# ????SummarizationMiddleware????
graph = create_agent(
    model=model,
    tools=[],   # ?????????????????
    middleware=[
        SummarizationMiddleware(
            model=model,                     # ????????????????
            trigger=("messages", 5),         # ??????5??????
            keep=("messages", 3),            # ????????3???
        )
    ],
    system_prompt="你是一个乐于助人的助手。"
)