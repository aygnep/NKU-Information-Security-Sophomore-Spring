import os
from dotenv import load_dotenv
from deepagents import create_deep_agent
from deepagents.backends import StoreBackend
from langchain_openai import ChatOpenAI

load_dotenv()

model = ChatOpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    model=os.getenv("OPENAI_MODEL"),
    temperature=0.7,
)

graph = create_deep_agent(
    model=model,
    tools=[],
    backend=StoreBackend(namespace=lambda ctx: "shared_storage"),
)