from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from dotenv import load_dotenv
from langchain.messages import HumanMessage,AIMessage,ToolMessage
import os
from typing import Literal
from langchain_core.tools import tool
from tavily import TavilyClient
from langchain_openai import ChatOpenAI

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["general", "news", "finance"] = "general",
    include_raw_content: bool = False,
):
    """
    Search the internet for information using Tavily search engine
    """
    search_docs = tavily_client.search(
        query,
        max_results=max_results,
        include_raw_content=include_raw_content,
        topic=topic,
    )
    return search_docs

model = ChatOpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),        # ????? base_url
    api_key=os.getenv("OPENAI_API_KEY"),          # ?????? API Key
    model=os.getenv("OPENAI_MODEL"),
    temperature=0.7,
)

# ????SummarizationMiddleware????
graph = create_agent(
    model=model,
    tools=[internet_search],
    middleware=[
        SummarizationMiddleware(
            model=model,
            trigger=("messages", 5),   # ?????? 5 ??????
            keep=("messages", 3),      # ???????? 3 ???
        )
    ],
)