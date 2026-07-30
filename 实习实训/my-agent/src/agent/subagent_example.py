import os
from dotenv import load_dotenv
from deepagents import create_deep_agent, CompiledSubAgent
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from tavily import TavilyClient

load_dotenv()

model = ChatOpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    model=os.getenv("OPENAI_MODEL"),
    temperature=0.7,
)

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def internet_search(query: str) -> str:
    """??Tavily?????"""
    result = tavily.search(query, max_results=3)
    return str(result.get("results", []))

research_subagent = {
    "name": "research-agent",
    "description": "负责联网搜索，收集关于某个主题的原始信息。",
    "system_prompt": "你是一个专业的研究员。使用internet_search工具查找用户指定的信息，并以清晰列表形式返回。",
    "tools": [internet_search],
}

summary_subagent = {
    "name": "summary-agent",
    "description": "将研究资料整理成简洁的报告。",
    "system_prompt": "你是一个专业的总结者。请根据提供的原始信息，生成一份结构清晰、要点突出的总结报告。",
    "tools": [],  # 总结任务一般不需要额外工具，直接让大模型处理即可
}

graph = create_deep_agent(
    model=model,
    subagents=[research_subagent,summary_subagent],
    system_prompt="""你是任务协调者。对于需要搜寻信息并总结的任务，请按以下步骤：
1. 调用 task 工具，指定 subagent_type="research-agent"，让搜索子智能体收集信息。
2. 将获得的信息作为输入，再次调用 task 工具，指定 subagent_type="summary-agent"，让总结子智能体生成报告。
3. 将最终报告呈现给用户。
"""
)

