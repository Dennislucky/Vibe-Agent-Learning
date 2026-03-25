"""
第10章 - 工具集
研究助手可使用的所有工具
"""
import datetime
import json


# ============================================
# 工具函数
# ============================================

def search(query: str) -> str:
    """搜索信息（模拟）"""
    knowledge = {
        "ai agent": (
            "AI Agent（智能体）是能够自主感知环境、做出决策并采取行动的人工智能系统。"
            "2024-2025年的趋势包括：1) 多模态 Agent 越来越普及；"
            "2) 多 Agent 协作成为主流模式；3) Agent 的工具生态快速发展；"
            "4) MCP（Model Context Protocol）成为工具调用标准。"
        ),
        "python": "Python 是最流行的 AI 开发语言，3.12 版本引入了性能优化和新的类型语法。",
        "langchain": "LangChain 是构建 LLM 应用的主流框架，3.0 版本更注重模块化和 LangGraph 集成。",
        "rag": "RAG 技术持续进化，最新趋势包括 GraphRAG（图谱增强检索）和 Agentic RAG（Agent 驱动的自适应检索）。",
        "transformer": "Transformer 架构是现代 AI 的基础，最新进展包括 Mamba（状态空间模型）等替代架构。",
    }
    query_lower = query.lower()
    for key, value in knowledge.items():
        if key in query_lower:
            return value
    return f"搜索 '{query}' 的结果：暂未找到高相关度的信息。"


def calculate(expression: str) -> str:
    """安全计算数学表达式"""
    allowed = set("0123456789+-*/.() ")
    if not all(c in allowed for c in expression):
        return "错误：只支持数字和 +-*/.()"
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return f"{expression} = {result}"
    except Exception as e:
        return f"计算错误：{e}"


def get_time() -> str:
    """获取当前时间"""
    return datetime.datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")


def write_content(topic: str, length: str = "200字") -> str:
    """
    生成写作内容的提示
    注意：实际生成由 LLM 完成，这个工具是给 LLM 的指令
    """
    return f"请根据之前的对话和搜索结果，撰写一段关于「{topic}」的内容，约 {length}。"


def get_weather(city: str) -> str:
    """查询天气"""
    data = {
        "北京": "晴，18-26℃",
        "上海": "多云，20-28℃",
        "深圳": "阵雨，24-30℃",
    }
    return data.get(city, f"暂无 {city} 天气数据")


# ============================================
# 工具注册表和 Schema
# ============================================

TOOL_FUNCTIONS = {
    "search": search,
    "calculate": calculate,
    "get_time": get_time,
    "write_content": write_content,
    "get_weather": get_weather,
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search",
            "description": "搜索技术相关信息和最新趋势",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词"}
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算数学表达式",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "数学表达式"}
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "获取当前日期和时间",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_content",
            "description": "生成指定主题的写作内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "写作主题"},
                    "length": {"type": "string", "description": "目标字数，如 200字、500字"},
                },
                "required": ["topic"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询城市天气",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称"}
                },
                "required": ["city"],
            },
        },
    },
]
