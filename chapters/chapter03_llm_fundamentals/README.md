# 第3章：大语言模型基础

## 📖 本章目标

学完本章，你将能够：
- 理解 LLM 是什么以及它如何工作
- 掌握 Prompt Engineering 的核心技巧
- 学会使用 OpenAI API 调用 LLM
- 理解 temperature、token 等核心参数

---

## 3.1 什么是大语言模型（LLM）

### 简单理解

LLM 可以类比为一个"超级文字接龙选手"：

```
输入: "今天天气"
LLM 思考: 下一个最可能的词是什么？
    → "真" (概率 30%)
    → "不" (概率 25%)
    → "很" (概率 20%)
LLM 选择: "真"
继续: "今天天气真" → "好" (概率 45%)
最终: "今天天气真好"
```

**本质上，LLM 就是一个超大规模的"下一个词预测器"**，但因为它在海量文本上训练，它学会了语言的规律、知识、甚至推理能力。

### LLM 的核心特性

| 特性 | 说明 | 对 Agent 的意义 |
|------|------|----------------|
| 语言理解 | 能理解自然语言指令 | Agent 能理解用户意图 |
| 知识存储 | 训练时记住了大量知识 | Agent 有基础知识库 |
| 推理能力 | 能进行逻辑推理 | Agent 能规划和决策 |
| 代码生成 | 能生成可执行代码 | Agent 能编程解决问题 |
| 指令遵循 | 能按照指令格式输出 | Agent 能按规范调用工具 |

---

## 3.2 关键概念

### Token（词元）

LLM 不是按"字"处理文本，而是按 **Token** 处理：

```
英文: "Hello, world!" → ["Hello", ",", " world", "!"]  = 4 tokens
中文: "你好世界" → ["你好", "世界"]  = 2 tokens（大约）

💡 经验法则：
- 英文：1 token ≈ 0.75 个单词
- 中文：1 token ≈ 1-2 个汉字
- GPT-4o 的上下文窗口：128K tokens（约 10 万字）
```

### Temperature（温度）

控制 LLM 输出的"随机性"：

```
temperature = 0.0  → 最确定的回答（同一问题总是相同答案）
                      适用于：数据分析、代码生成、Agent 决策
                      
temperature = 0.7  → 适度随机（有一定创意）
                      适用于：一般对话、写作
                      
temperature = 1.0  → 高随机性（非常有创意，但可能不靠谱）
                      适用于：创意写作、头脑风暴
```

**对 Agent 来说，通常使用低温度（0-0.3），因为我们需要 Agent 的决策稳定可靠。**

### System Prompt（系统提示词）

告诉 LLM "你是谁"和"怎么做"：

```python
messages = [
    {
        "role": "system",    # 系统角色 — 设定 LLM 的身份和规则
        "content": "你是一个有用的助手，善于回答编程问题。"
    },
    {
        "role": "user",      # 用户角色 — 用户的输入
        "content": "什么是Python的装饰器？"  
    },
    {
        "role": "assistant", # 助手角色 — LLM 的回复
        "content": "装饰器是..."
    }
]
```

---

## 3.3 Prompt Engineering 核心技巧

### 技巧1：角色设定

```python
# ❌ 不好的 Prompt
"帮我写一段代码"

# ✅ 好的 Prompt
"你是一个资深 Python 开发者。请帮我写一个读取 CSV 文件并计算平均值的函数。
要求：使用 pandas 库，包含异常处理，添加类型注解。"
```

### 技巧2：Few-shot（给例子）

```python
prompt = """
请将以下文本分类为"正面"或"负面"。

示例：
文本：这个产品非常好用！→ 正面
文本：太差了，完全不能用 → 负面
文本：一般般吧 → 负面

现在请分类：
文本：这家餐厅的菜很好吃，服务也不错 → 
"""
```

### 技巧3：思维链（Chain of Thought）

```python
prompt = """
请一步一步思考以下问题：

一个书店有 45 本书，卖出了 1/3，又进了 20 本，现在有多少本？

让我们一步一步分析：
1. 初始数量：45 本
2. 卖出：45 × 1/3 = 15 本
3. 剩余：45 - 15 = 30 本
4. 进货：30 + 20 = 50 本
答案：50 本
"""
```

### 技巧4：结构化输出

```python
prompt = """
请分析以下代码，以 JSON 格式返回结果：

```python
def add(a, b):
    return a + b
```

请返回以下格式：
{
    "function_name": "函数名",
    "parameters": ["参数列表"],
    "return_type": "返回值类型",
    "description": "功能描述"
}
"""
```

**这对 Agent 至关重要！Agent 需要 LLM 以固定格式输出决策，才能被程序解析。**

---

## 3.4 动手实践：调用 OpenAI API

### 基础调用

```python
"""
第3章示例1：基础 LLM 调用
"""
import sys
sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name

client = get_openai_client()
model = get_model_name()

# 最简单的 API 调用
response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "user", "content": "用一句话解释什么是 AI Agent"}
    ]
)

print(response.choices[0].message.content)
```

### 使用 System Prompt

```python
"""
第3章示例2：System Prompt 的作用
"""
# 不同的 system prompt 会让 LLM 表现出不同的"人格"

# 人格1：专业程序员
messages_programmer = [
    {"role": "system", "content": "你是一个资深 Python 程序员，回答简洁专业。"},
    {"role": "user", "content": "什么是装饰器？"}
]

# 人格2：小学老师  
messages_teacher = [
    {"role": "system", "content": "你是一个耐心的小学老师，用最简单的语言和比喻来解释概念。"},
    {"role": "user", "content": "什么是装饰器？"}
]
```

### 控制输出格式

```python
"""
第3章示例3：让 LLM 输出结构化 JSON
"""
import json

response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": "system",
            "content": "你是一个任务分析助手。请将用户的请求分解为步骤，并以 JSON 格式输出。"
        },
        {
            "role": "user",
            "content": "帮我分析这个月的销售数据并发送报告给老板"
        }
    ],
    response_format={"type": "json_object"},  # 强制 JSON 输出
    temperature=0,  # 低温度保证稳定
)

result = json.loads(response.choices[0].message.content)
print(json.dumps(result, indent=2, ensure_ascii=False))
```

---

## 3.5 流式输出（Streaming）

在实际应用中，我们通常使用流式输出来提升用户体验：

```python
"""
第3章示例4：流式输出
"""

stream = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "user", "content": "写一首关于编程的短诗"}
    ],
    stream=True,  # 开启流式输出
)

# 逐字显示（打字机效果）
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()  # 换行
```

---

## 3.6 对话历史管理

LLM 本身是无状态的，"记忆"需要我们自己管理：

```python
"""
第3章示例5：多轮对话管理
"""

class ChatSession:
    """简单的多轮对话管理"""

    def __init__(self, system_prompt: str = "你是一个有用的助手。"):
        self.messages = [{"role": "system", "content": system_prompt}]

    def chat(self, user_input: str) -> str:
        # 添加用户消息
        self.messages.append({"role": "user", "content": user_input})

        # 调用 LLM
        response = client.chat.completions.create(
            model=model,
            messages=self.messages,
        )
        assistant_reply = response.choices[0].message.content

        # 保存助手回复到历史
        self.messages.append({"role": "assistant", "content": assistant_reply})
        return assistant_reply

# 使用
session = ChatSession("你是一个Python编程助手。")
print(session.chat("什么是列表推导式？"))
print(session.chat("给我一个例子"))       # LLM 记得上文在讨论列表推导式
print(session.chat("如何加入条件过滤？"))  # LLM 继续基于上下文回答
```

---

## 3.7 本章小结

```
本章关键知识点：

✅ LLM 本质是"下一个词预测器"，但具备理解、推理、生成能力
✅ Token 是 LLM 处理文本的基本单位
✅ Temperature 控制输出的随机性，Agent 通常用低温度
✅ Prompt Engineering 四大技巧：角色设定、Few-shot、思维链、结构化输出
✅ 对话历史需要手动管理（LLM 本身是无状态的）
✅ 结构化输出对 Agent 至关重要 — Agent 需要解析 LLM 的决策
```

## ➡️ 下一章

[第4章：工具使用与函数调用](../chapter04_tool_use/README.md) — 学习如何给 Agent 装上"手脚"
