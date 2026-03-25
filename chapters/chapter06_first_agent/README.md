# 第6章：构建你的第一个 Agent 🚀

## 📖 本章目标

这是实战篇的第一章！你将：
- 从零构建一个完整的 AI Agent
- 整合前5章学到的所有知识
- 实现一个能对话、使用工具、有记忆的 Agent

---

## 6.1 我们要构建什么？

一个**个人助手 Agent**，能够：
- 💬 自然语言对话
- 🔧 使用工具（查天气、计算、搜索）
- 💾 记住对话历史
- 🔄 自动决策是否需要调用工具

```
用户: "北京天气怎么样？如果温度超过25度，帮我算一下需要开空调几小时（24度到25度）"
                    │
                    ▼
        ┌─────────────────────┐
        │   Agent 思考循环     │
        │                     │
        │  1. 查天气 ✅        │
        │  2. 判断温度 ✅      │
        │  3. 计算 ✅          │
        │  4. 组织回答 ✅      │
        └─────────────────────┘
                    │
                    ▼
Agent: "北京今天26℃，超过25度了。假设空调降温速率为每小时1度，
       你只需要开1小时空调就能降到25度。"
```

---

## 6.2 代码架构

```
chapter06_first_agent/
├── README.md           # 本文件
├── agent.py            # Agent 核心实现
├── tools.py            # 工具定义
└── run.py              # 运行 Agent 的入口
```

---

## 6.3 第一步：定义工具

工具是 Agent 的"手脚"。我们定义几个实用工具：

```python
# tools.py 中的工具定义

# 1. 天气查询工具
def get_weather(city: str) -> str: ...

# 2. 数学计算工具
def calculate(expression: str) -> str: ...

# 3. 知识搜索工具
def search(query: str) -> str: ...

# 4. 当前时间工具
def get_current_time() -> str: ...
```

每个工具需要：
- **函数实现**：Python 函数
- **Schema 描述**：告诉 LLM 这个工具做什么、需要什么参数

---

## 6.4 第二步：实现 Agent 核心循环

```python
class SimpleAgent:
    def __init__(self):
        self.client = get_openai_client()
        self.memory = []  # 对话历史
        self.tools = ...  # 工具定义

    def chat(self, user_input: str) -> str:
        # 1. 将用户消息加入记忆
        self.memory.append({"role": "user", "content": user_input})

        # 2. 调用 LLM（可能触发工具调用）
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.memory,
            tools=self.tools,
        )

        # 3. 如果 LLM 要调用工具 → 执行工具 → 再调用 LLM
        # 4. 如果 LLM 直接回答 → 返回

        # 5. 保存回答到记忆
        self.memory.append({"role": "assistant", "content": answer})
        return answer
```

---

## 6.5 第三步：工具调用循环

关键代码 — 处理 LLM 可能需要多次调用工具的情况：

```python
def _process_response(self, response):
    """处理 LLM 响应，可能需要多次工具调用"""
    message = response.choices[0].message

    while message.tool_calls:
        # 记录 LLM 的工具调用决策
        self.memory.append(message)

        # 执行每个工具调用
        for tool_call in message.tool_calls:
            result = self._execute_tool(tool_call)
            self.memory.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

        # 再次调用 LLM（它可能还需要更多工具，或者可以回答了）
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.memory,
            tools=self.tools,
        )
        message = response.choices[0].message

    return message.content
```

---

## 6.6 运行你的 Agent

```bash
cd chapters/chapter06_first_agent
python run.py
```

交互示例：
```
🤖 个人助手 Agent（输入 quit 退出）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

你: 你好
🤖: 你好！我是你的个人助手，我可以帮你查天气、做计算、搜索信息。有什么需要帮助的吗？

你: 北京天气怎么样
🔧 调用工具: get_weather({"city": "北京"})
📋 结果: 晴天，气温 18-26℃，空气质量良
🤖: 北京今天晴天，气温在18到26℃之间，空气质量良好，挺适合出门的！

你: 帮我算一下 (26 - 18) * 2.5
🔧 调用工具: calculate({"expression": "(26 - 18) * 2.5"})
📋 结果: 20.0
🤖: (26 - 18) × 2.5 = 20.0

你: 刚才查的哪个城市的天气？
🤖: 刚才查的是北京的天气。     ← Agent 有记忆！

你: quit
再见！👋
```

---

## 6.7 完整代码

所有代码文件在本目录下：

- [tools.py](./tools.py) — 工具定义和实现
- [agent.py](./agent.py) — Agent 核心类
- [run.py](./run.py) — 交互式运行入口

---

## 6.8 本章小结

```
本章实现要点：

✅ 定义了 4 个工具（天气、计算、搜索、时间）
✅ 实现了 Agent 核心循环：接收输入 → LLM 决策 → 工具调用 → 生成回答
✅ 支持多轮对话和记忆
✅ 支持连续工具调用（LLM 可以调用多个工具后再回答）
✅ 完整的目交互式入口
```

## ➡️ 下一章

[第7章：ReAct 模式 Agent](../chapter07_react_agent/README.md) — 让 Agent 学会"先思考再行动"
