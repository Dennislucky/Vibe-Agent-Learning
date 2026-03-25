# 第4章：工具使用与函数调用（Function Calling）

## 📖 本章目标

学完本章，你将能够：
- 理解 Function Calling 的原理和工作流程
- 学会定义工具的 Schema（结构描述）
- 使用 OpenAI API 实现 Function Calling
- 构建一个能使用多种工具的 LLM

---

## 4.1 为什么需要工具？

LLM 有两个核心限制：

```
限制1：知识截止 ——  LLM 不知道"现在"发生了什么
  用户问："今天天气怎么样？"
  LLM 答："我的训练数据截止到 xxx，无法获取实时天气"

限制2：无法执行 —— LLM 不能真正"做事"
  用户问："帮我发一封邮件"
  LLM 答："好的，以下是邮件模板..." （但没有真正发送）
```

**工具（Tools）就是解决这两个问题的关键：让 LLM 能够调用外部函数来获取信息或执行操作。**

---

## 4.2 Function Calling 工作流程

```
┌──────────────────────────────────────────────────────────┐
│                Function Calling 工作流程                  │
│                                                          │
│  1. 用户发送请求                                          │
│     "北京现在天气怎么样？"                                 │
│              │                                           │
│              ▼                                           │
│  2. LLM 分析请求，决定调用哪个工具                         │
│     → 决定调用 get_weather(city="北京")                   │
│              │                                           │
│              ▼                                           │
│  3. 程序执行工具函数，获取结果                              │
│     → get_weather("北京") → "晴天，25℃"                  │
│              │                                           │
│              ▼                                           │
│  4. 将工具结果返回给 LLM                                  │
│     → LLM 收到 "晴天，25℃"                               │
│              │                                           │
│              ▼                                           │
│  5. LLM 组织自然语言回答                                   │
│     → "北京现在是晴天，温度 25℃，适合户外活动"              │
└──────────────────────────────────────────────────────────┘

重点：LLM 不直接执行函数！
     LLM 只是告诉你"我想调用什么函数"，实际执行由你的代码完成。
```

---

## 4.3 定义工具 Schema

工具 Schema 告诉 LLM 有哪些工具可用、每个工具需要什么参数：

```python
# OpenAI Function Calling 的工具定义格式
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",                 # 工具名称
            "description": "获取指定城市的当前天气",   # 工具描述（LLM 根据这个决定是否调用）
            "parameters": {                         # 参数定义（JSON Schema 格式）
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，如：北京、上海"
                    }
                },
                "required": ["city"]               # 必填参数
            }
        }
    }
]
```

### Schema 设计的最佳实践

| 要素 | 好的做法 | 不好的做法 |
|------|---------|-----------|
| name | `get_weather` 清晰描述功能 | `func1` 含糊不清 |
| description | "获取指定城市的当前天气信息" | "天气" 太简短 |
| parameters | 明确类型和说明 | 缺少 description |
| required | 只标记真正必须的参数 | 把所有参数都标记必填 |

---

## 4.4 实战：完整的 Function Calling

```python
"""
第4章核心示例：Function Calling 完整流程
"""
import json
import sys
sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name


# ============================================
# 步骤1：定义工具函数（实际执行的代码）
# ============================================

def get_weather(city: str) -> str:
    """获取城市天气（模拟）"""
    weather_data = {
        "北京": "晴天，气温 18-26℃，空气质量良",
        "上海": "多云，气温 20-28℃，湿度较高",
        "深圳": "阵雨，气温 24-30℃，记得带伞",
    }
    return weather_data.get(city, f"抱歉，暂无 {city} 的天气数据")


def calculate(expression: str) -> str:
    """计算数学表达式"""
    try:
        allowed = set("0123456789+-*/.() ")
        if not all(c in allowed for c in expression):
            return "错误：包含不允许的字符"
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"计算错误：{e}"


def search_knowledge(query: str) -> str:
    """搜索知识（模拟）"""
    knowledge = {
        "python": "Python 是一种广泛使用的高级编程语言，由 Guido van Rossum 创建",
        "ai agent": "AI Agent 是能够自主感知环境、做出决策并采取行动的人工智能系统",
        "langchain": "LangChain 是一个用于构建 LLM 应用的开源框架",
    }
    for key, value in knowledge.items():
        if key in query.lower():
            return value
    return f"暂无关于 '{query}' 的相关知识"


# ============================================
# 步骤2：定义工具 Schema（告诉 LLM 有哪些工具）
# ============================================

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的当前天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，如：北京、上海、深圳"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算数学表达式，支持加减乘除",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，如：(10 + 20) * 3"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": "搜索知识库获取相关信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词"
                    }
                },
                "required": ["query"]
            }
        }
    },
]

# 工具名称到函数的映射
tool_functions = {
    "get_weather": get_weather,
    "calculate": calculate,
    "search_knowledge": search_knowledge,
}


# ============================================
# 步骤3：实现 Function Calling 完整流程
# ============================================

def chat_with_tools(user_input: str) -> str:
    """使用 Function Calling 的完整对话流程"""
    client = get_openai_client()
    model = get_model_name()

    messages = [
        {"role": "system", "content": "你是一个有用的助手，可以使用工具来帮助用户。"},
        {"role": "user", "content": user_input},
    ]

    print(f"\n用户: {user_input}")
    print("-" * 40)

    # 第一次调用：LLM 决定是否使用工具
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,
        tool_choice="auto",  # auto=LLM自己决定, required=必须调用工具
    )

    message = response.choices[0].message

    # 如果 LLM 决定调用工具
    if message.tool_calls:
        # 将 LLM 的 tool_calls 消息加入历史
        messages.append(message)

        # 逐个执行工具调用
        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)

            print(f"🔧 调用工具: {func_name}({func_args})")

            # 执行对应的函数
            func = tool_functions[func_name]
            result = func(**func_args)

            print(f"📋 工具结果: {result}")

            # 将工具结果加入消息历史
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

        # 第二次调用：LLM 根据工具结果生成最终回答
        final_response = client.chat.completions.create(
            model=model,
            messages=messages,
        )
        answer = final_response.choices[0].message.content
    else:
        # LLM 决定不使用工具，直接回答
        answer = message.content

    print(f"\n🤖 回答: {answer}")
    return answer
```

---

## 4.5 并行工具调用

LLM 可以同时调用多个工具：

```python
# 用户问："北京和上海的天气分别怎么样？"
# LLM 会同时调用两次 get_weather

# response.choices[0].message.tool_calls 会包含两个调用：
# tool_calls[0]: get_weather(city="北京")
# tool_calls[1]: get_weather(city="上海")
```

---

## 4.6 工具设计原则

### 原则1：单一职责
```python
# ❌ 一个工具做太多事
"get_weather_and_news"  # 又查天气又查新闻

# ✅ 每个工具只做一件事
"get_weather"  # 只查天气
"get_news"     # 只查新闻
```

### 原则2：清晰的描述
```python
# ❌ 描述不清
{"description": "获取数据"}

# ✅ 描述清晰
{"description": "获取指定城市的当前天气，包括温度、天气状况和空气质量"}
```

### 原则3：安全性
```python
# ❌ 不安全 — 允许执行任意代码
def execute_code(code: str):
    return eval(code)  

# ✅ 安全 — 限制只允许数学表达式
def calculate(expression: str):
    allowed = set("0123456789+-*/.() ")
    if not all(c in allowed for c in expression):
        return "错误：包含不允许的字符"
    return str(eval(expression, {"__builtins__": {}}, {}))
```

---

## 4.7 动手实践

完整的可运行代码请参见 [demo_function_calling.py](./demo_function_calling.py)。

运行后你会看到 LLM 是如何：
1. 分析用户请求
2. 决定调用哪个工具
3. 获取工具结果
4. 组织最终回答

---

## 4.8 本章小结

```
本章关键知识点：

✅ Function Calling 让 LLM 能够"使用工具"
✅ LLM 不直接执行函数，而是告诉你要调用什么函数
✅ 工具 Schema 使用 JSON Schema 格式定义
✅ 完整流程：用户输入 → LLM 决策 → 执行工具 → 结果回传 → LLM 回答
✅ 工具设计三原则：单一职责、清晰描述、安全性
```

## ➡️ 下一章

[第5章：记忆与状态管理](../chapter05_memory_and_state/README.md) — 让 Agent 拥有"记忆力"
