"""
第4章示例：Function Calling 完整演示
运行前请配置 .env 文件中的 API Key
"""
import json
import sys

sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name


# ============================================
# 工具函数定义
# ============================================

def get_weather(city: str) -> str:
    """获取城市天气（模拟数据）"""
    weather_data = {
        "北京": "晴天，气温 18-26℃，空气质量良",
        "上海": "多云，气温 20-28℃，湿度较高",
        "深圳": "阵雨，气温 24-30℃，记得带伞",
        "杭州": "晴转多云，气温 19-27℃，适宜出行",
    }
    return weather_data.get(city, f"暂无 {city} 的天气数据")


def calculate(expression: str) -> str:
    """安全地计算数学表达式"""
    allowed = set("0123456789+-*/.() ")
    if not all(c in allowed for c in expression):
        return "错误：包含不允许的字符"
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"计算错误：{e}"


def search_knowledge(query: str) -> str:
    """搜索知识库（模拟数据）"""
    knowledge = {
        "python": "Python 是一种广泛使用的高级编程语言，由 Guido van Rossum 于 1991 年创建。它以简洁易读的语法著称。",
        "ai agent": "AI Agent（智能体）是能够自主感知环境、做出决策并采取行动来完成目标的人工智能系统。核心组件包括 LLM、工具、记忆和规划。",
        "langchain": "LangChain 是一个用于构建 LLM 应用和 AI Agent 的开源框架，提供了工具集成、记忆管理、链式调用等功能。",
        "rag": "RAG（检索增强生成）是一种将外部知识检索与 LLM 生成结合的技术，能让 AI 基于最新或专业知识回答问题。",
    }
    for key, value in knowledge.items():
        if key in query.lower():
            return value
    return f"暂无关于 '{query}' 的信息"


# ============================================
# 工具 Schema 定义
# ============================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的当前天气信息，包括温度、天气状况",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，如：北京、上海、深圳",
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
            "description": "计算数学表达式，支持加减乘除和括号",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，如：(10 + 20) * 3",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": "搜索知识库，获取关于技术概念的信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词，如：Python、AI Agent",
                    }
                },
                "required": ["query"],
            },
        },
    },
]

# 工具名到函数的映射
TOOL_FUNCTIONS = {
    "get_weather": get_weather,
    "calculate": calculate,
    "search_knowledge": search_knowledge,
}


# ============================================
# Function Calling 核心函数
# ============================================

def chat_with_tools(user_input: str):
    """使用 Function Calling 的完整对话流程"""
    client = get_openai_client()
    model = get_model_name()

    print(f"\n{'='*50}")
    print(f"  用户: {user_input}")
    print(f"{'='*50}")

    messages = [
        {
            "role": "system",
            "content": "你是一个有用的助手，根据用户需求使用合适的工具来回答。回答要简洁友好。",
        },
        {"role": "user", "content": user_input},
    ]

    # 第一次调用 LLM：决定是否调用工具
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
    )

    message = response.choices[0].message

    # 检查 LLM 是否决定调用工具
    if message.tool_calls:
        print(f"\n  LLM 决定调用 {len(message.tool_calls)} 个工具：")
        messages.append(message)

        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)

            print(f"  🔧 {func_name}({json.dumps(func_args, ensure_ascii=False)})")

            # 执行工具函数
            func = TOOL_FUNCTIONS[func_name]
            result = func(**func_args)
            print(f"  📋 结果: {result}")

            # 将工具结果添加到消息历史
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

        # 第二次调用 LLM：根据工具结果生成最终回答
        final_response = client.chat.completions.create(
            model=model,
            messages=messages,
        )
        answer = final_response.choices[0].message.content
    else:
        print("\n  LLM 决定直接回答（不使用工具）")
        answer = message.content

    print(f"\n  🤖 最终回答: {answer}")
    print()
    return answer


# ============================================
# 演示
# ============================================

if __name__ == "__main__":
    print("\n" + "🔧 第4章：Function Calling 演示".center(46))

    # 测试不同类型的请求
    test_queries = [
        "北京今天天气怎么样？",
        "帮我计算 (100 + 200) * 3 / 2",
        "什么是 AI Agent？",
        "北京和上海的天气分别怎么样？",  # 并行工具调用
        "你好！",  # 不需要工具的请求
    ]

    for query in test_queries:
        chat_with_tools(query)
