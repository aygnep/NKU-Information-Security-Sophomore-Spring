import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import LLMToolSelectorMiddleware
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

load_dotenv()

model = ChatOpenAI(
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
    model=os.getenv("OPENAI_MODEL"),
    temperature=0.7,
)

# ????????
@tool
def calculate(expression: str) -> str:
    """执行数学计算，支持加减乘除和括号。例如'2+3*4' 返回 '14'"""
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"计算错误: {e}"

# ?????????????????????
@tool
def send_email(recipient: str, subject: str, body: str) -> str:
    """??????????"""
    return f"模拟发送邮件至 {recipient}"

@tool
def get_weather(city: str) -> str:
    """???????????模拟"""
    return f"{city}的天气是晴天，25度"

@tool
def search_news(keyword: str) -> str:
    """????????"""
    return f"??'{keyword}'??????????"

@tool
def play_music(song_name: str) -> str:
    """????????"""
    return f"?????{song_name}?"

# ????
tools = [calculate, send_email, get_weather, search_news, play_music]

graph = create_agent(
    model=model,
    tools=tools,
    middleware=[
        LLMToolSelectorMiddleware(
            model=model,                # ????????????????
            max_tools=2,               # ??????2???????always_include??
            always_include=["calculate"],  # ????calculate??????max_tools
        )
    ],
    system_prompt="???????????????????????"
)