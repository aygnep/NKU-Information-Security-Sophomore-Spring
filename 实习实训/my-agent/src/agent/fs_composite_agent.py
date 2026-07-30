import os
from dotenv import load_dotenv
from deepagents import create_deep_agent
from deepagents.backends import StateBackend, StoreBackend, CompositeBackend
from langchain_openai import ChatOpenAI

load_dotenv()

model = ChatOpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    model=os.getenv("OPENAI_MODEL"),
    temperature=0.7,
)

def composite_backend(runtime):
    return CompositeBackend(
        default=StateBackend(runtime),                     # ?????StateBackend
        routes={
            "/memories/": StoreBackend(namespace=lambda ctx: "memories")  # ???? /memories/ ???StoreBackend
        }
    )

graph = create_deep_agent(
    model=model,
    tools=[],
    backend=composite_backend,
    system_prompt="""文件系统路由规则：
- 路径以 /memories/ 开头的文件会长期保存（跨会话）
- 其他路径的文件只在当前会话有效
"""
)