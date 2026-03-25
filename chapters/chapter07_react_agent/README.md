# 第7章：ReAct 模式 Agent

## 📖 本章目标

学完本章，你将能够：
- 深入理解 ReAct（Reasoning + Acting）模式
- 手动实现一个 ReAct Agent
- 使用 LangChain 快速构建 ReAct Agent
- 理解 ReAct 与简单 Function Calling 的区别

---

## 7.1 什么是 ReAct 模式？

ReAct = **Re**asoning（推理） + **Act**ing（行动）

与简单的 Function Calling 不同，ReAct 要求 Agent **在每次行动前先说出自己的思考过程**：

```
传统 Function Calling:
  用户 → LLM → 调用工具 → 回答
  （LLM 的思考是隐式的）

ReAct 模式:
  用户 → Thought（我需要...） → Action（调用工具） → Observation（结果） → 
       → Thought（根据结果...） → Action/Answer
  （LLM 的思考是显式的、可追踪的）
```

### 为什么 ReAct 更好？

| 特性 | 简单 Function Calling | ReAct |
|------|---------------------|-------|
| 推理过程 | 隐式（黑盒） | 显式（可追踪） |
| 人类可读性 | 只看到工具调用 | 能看到"为什么"调用 |
| 复杂任务 | 容易出错 | 更准确 |
| 调试难度 | 难，不知道哪步出错 | 容易，能看到思考链 |

---

## 7.2 ReAct 的工作流程

```
用户问题: "苹果公司和微软哪个市值更高？"

Thought 1: 我需要分别查询苹果和微软的市值，然后进行比较
Action 1:  search("苹果公司 市值")
Observation 1: 苹果公司当前市值约 3.4 万亿美元

Thought 2: 已经得到苹果的市值，现在需要查询微软的市值
Action 2:  search("微软 市值")
Observation 2: 微软当前市值约 3.1 万亿美元

Thought 3: 苹果市值 3.4 万亿 > 微软 3.1 万亿，苹果更高
Action 3:  finish("苹果公司市值（约3.4万亿美元）高于微软（约3.1万亿美元）")
```

---

## 7.3 手动实现 ReAct Agent

核心思路：通过 Prompt 让 LLM 按 Thought/Action/Observation 格式输出。

```python
REACT_SYSTEM_PROMPT = """你是一个有用的助手，使用 ReAct（推理+行动）模式来回答问题。

你可以使用以下工具：
{tools_description}

请严格按照以下格式回答：

Thought: <你的思考过程>
Action: <工具名称>
Action Input: <参数，JSON格式>

当你有了足够信息可以回答时：
Thought: <总结思考>
Final Answer: <最终回答>

重要规则：
1. 每次只执行一个 Action
2. 等待 Observation 后再继续思考
3. 不要编造工具结果
"""
```

完整实现请看 [react_agent.py](./react_agent.py)。

---

## 7.4 使用 LangChain 构建 ReAct Agent

LangChain 提供了开箱即用的 ReAct Agent：

```python
"""使用 LangChain 快速构建 ReAct Agent"""
from langchain_openai import ChatOpenAI
from langchain.agents import create_react_agent, AgentExecutor
from langchain.tools import Tool
from langchain import hub

# 1. 初始化 LLM
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# 2. 定义工具
tools = [
    Tool(name="search", func=search_func, description="搜索信息"),
    Tool(name="calculate", func=calc_func, description="数学计算"),
]

# 3. 获取 ReAct prompt 模板
prompt = hub.pull("hwchase17/react")

# 4. 创建 Agent
agent = create_react_agent(llm, tools, prompt)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 5. 运行
result = executor.invoke({"input": "北京和上海哪个城市更热？"})
print(result["output"])
```

---

## 7.5 ReAct vs Function Calling 对比实验

```python
# 同一个问题，对比两种方式的行为

question = "如果北京气温超过25度，那比上海高多少度？"

# Function Calling 方式（第6章的 Agent）
# → 直接调用两次天气工具，然后回答

# ReAct 方式
# → Thought: 我需要先查北京天气
# → Action: get_weather("北京") 
# → Observation: 26℃
# → Thought: 北京26℃ > 25℃，需要查上海天气
# → Action: get_weather("上海")
# → Observation: 28℃
# → Thought: 北京26℃，上海28℃，北京比上海低2℃而不是高
# → Final Answer: 北京气温26℃确实超过25度，但实际上上海更热（28℃），
#                  北京比上海低2℃
```

ReAct 的优势在于：**推理过程可见，更容易发现和修正错误。**

---

## 7.6 运行示例

```bash
cd chapters/chapter07_react_agent
python react_agent.py
```

---

## 7.7 本章小结

```
本章关键知识点：

✅ ReAct = Reasoning + Acting，推理和行动交替进行
✅ 核心循环：Thought → Action → Observation → Thought → ...
✅ 优势：推理过程透明、可调试、复杂任务更准确
✅ 可以手动用 Prompt 实现，也可以用 LangChain 快速构建
✅ 适用场景：需要多步推理的复杂任务
```

## ➡️ 下一章

[第8章：多 Agent 协作系统](../chapter08_multi_agent/README.md) — 让多个 Agent 一起工作
