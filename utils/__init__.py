"""
公共工具函数
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

# 加载 .env 文件
load_dotenv()


def get_openai_client() -> OpenAI:
    """获取 OpenAI 客户端"""
    return OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    )


def get_model_name() -> str:
    """获取模型名称"""
    return os.getenv("MODEL_NAME", "gpt-4o-mini")


def chat_with_llm(messages: list[dict], model: str = None, **kwargs) -> str:
    """
    快捷调用 LLM 的函数

    Args:
        messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
        model: 模型名称，默认使用环境变量中的 MODEL_NAME
        **kwargs: 其他传给 API 的参数

    Returns:
        LLM 的回复文本
    """
    client = get_openai_client()
    model = model or get_model_name()

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        **kwargs,
    )
    return response.choices[0].message.content
