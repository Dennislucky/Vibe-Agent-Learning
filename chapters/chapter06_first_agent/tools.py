"""
第6章 - 工具定义
定义 Agent 可以使用的工具函数和 Schema
"""
import datetime
import json


# ============================================
# 工具函数实现
# ============================================

def get_weather(city: str) -> str:
    """获取城市天气（模拟数据，实际项目中对接天气 API）"""
    weather_data = {
        "北京": {"weather": "晴", "temp_high": 26, "temp_low": 18, "air": "良"},
        "上海": {"weather": "多云", "temp_high": 28, "temp_low": 20, "air": "优"},
        "深圳": {"weather": "阵雨", "temp_high": 30, "temp_low": 24, "air": "良"},
        "杭州": {"weather": "晴转多云", "temp_high": 27, "temp_low": 19, "air": "优"},
        "广州": {"weather": "雷阵雨", "temp_high": 31, "temp_low": 25, "air": "中"},
        "成都": {"weather": "阴", "temp_high": 22, "temp_low": 16, "air": "良"},
    }
    data = weather_data.get(city)
    if data:
        return (
            f"{city}天气：{data['weather']}，"
            f"气温 {data['temp_low']}-{data['temp_high']}℃，"
            f"空气质量{data['air']}"
        )
    return f"暂无 {city} 的天气数据"


def calculate(expression: str) -> str:
    """安全地计算数学表达式"""
    allowed = set("0123456789+-*/.() ")
    if not all(c in allowed for c in expression):
        return "错误：表达式包含不允许的字符，只支持数字和 +-*/.()"
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"计算错误：{e}"


def search(query: str) -> str:
    """搜索知识（模拟数据，实际项目中对接搜索 API）"""
    knowledge = {
        "python": "Python 是由 Guido van Rossum 创建的高级编程语言，以简洁优雅的语法著称。最新稳定版为 Python 3.12。",
        "ai agent": "AI Agent（智能体）是能够自主感知环境、推理决策、使用工具并采取行动来完成目标的人工智能系统。",
        "langchain": "LangChain 是用于构建 LLM 应用和 Agent 的开源框架，提供工具集成、记忆管理等功能。",
        "rag": "RAG（Retrieval-Augmented Generation）检索增强生成，通过检索外部知识来增强 LLM 的回答质量。",
        "transformer": "Transformer 是一种基于自注意力机制的神经网络架构，是 GPT、BERT 等大语言模型的基础。",
        "prompt engineering": "Prompt Engineering（提示工程）是设计和优化 LLM 输入提示的技术，以获得更好的输出结果。",
    }
    query_lower = query.lower()
    for key, value in knowledge.items():
        if key in query_lower:
            return value
    return f"暂无关于 '{query}' 的相关信息"


def get_current_time() -> str:
    """获取当前日期和时间"""
    now = datetime.datetime.now()
    return now.strftime("%Y年%m月%d日 %H:%M:%S")


# ============================================
# 工具 Schema 定义（OpenAI Function Calling 格式）
# ============================================

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的当前天气信息，包括天气状况、温度范围和空气质量",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "中国城市名称，如：北京、上海、深圳、杭州、广州、成都",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算数学表达式，支持加(+)减(-)乘(*)除(/)和括号",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，如 (10 + 20) * 3 / 2",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search",
            "description": "搜索知识库，获取关于技术概念或术语的详细解释",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词，如 Python、AI Agent、LangChain",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前的日期和时间",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
]

# 工具名称 → 函数映射
TOOL_FUNCTIONS = {
    "get_weather": get_weather,
    "calculate": calculate,
    "search": search,
    "get_current_time": get_current_time,
}
