import os
from pathlib import Path
from deepagents import create_deep_agent
from deepagents.backends import LocalShellBackend
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

BASE_DIR = Path(__file__).parent.resolve()

model = ChatOpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    model=os.getenv("OPENAI_MODEL"),
    temperature=0.2,
    extra_body={"enable_thinking": False},
)

backend = LocalShellBackend(
    root_dir=BASE_DIR,
    inherit_env=True,
    timeout=180,
    max_output_bytes=120000,
    virtual_mode=False,
)

graph = create_deep_agent(
    model=model,
    backend=backend,
    skills=["skills"],
)