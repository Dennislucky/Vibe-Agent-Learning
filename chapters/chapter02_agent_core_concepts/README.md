# 第2章：Agent 核心概念

## 📖 本章目标

学完本章，你将能够：
- 理解 Agent 的核心工作循环：感知-思考-行动
- 掌握主流 Agent 架构模式
- 理解 Agent 的四大核心组件

---

## 2.1 Agent 的工作循环

Agent 的运行可以抽象为一个不断循环的过程：

```
          ┌──────────────┐
          │   用户输入    │
          └──────┬───────┘
                 ▼
     ┌───────────────────────┐
     │      感知 Perceive     │  ← 接收输入，理解上下文
     └───────────┬───────────┘
                 ▼
     ┌───────────────────────┐
     │      思考 Reason       │  ← LLM 推理，规划下一步
     └───────────┬───────────┘
                 ▼
     ┌───────────────────────┐
     │      行动 Act          │  ← 执行操作（调用工具 / 回复）
     └───────────┬───────────┘
                 ▼
     ┌───────────────────────┐
     │      观察 Observe      │  ← 获取行动结果
     └───────────┬───────────┘
                 ▼
            任务完成？
           ╱        ╲
         是           否 ──→ 回到"思考"步骤
         ▼
     ┌───────────────────────┐
     │     返回最终结果       │
     └───────────────────────┘
```

### 用生活例子理解

想象你是一个厨师（Agent），接到一个订单"做一份番茄炒蛋"：

| 步骤 | Agent 行为 | 厨师行为 |
|------|-----------|---------|
| 感知 | 接收用户输入 | 看到订单 |
| 思考 | 分析需要哪些步骤 | 想好做菜步骤 |
| 行动 | 调用工具 | 拿番茄、打鸡蛋 |
| 观察 | 查看工具返回结果 | 看看炒得怎么样 |
| 判断 | 任务是否完成？ | 菜做好了吗？ |
| 循环 | 继续下一步 | 继续翻炒 / 装盘 |

---

## 2.2 Agent 的四大核心组件

```
┌──────────────────────────────────────────────┐
│                  AI Agent                     │
│                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  🧠 LLM  │  │  🔧 工具  │  │  💾 记忆  │   │
│  │  (大脑)   │  │  (手脚)   │  │  (经验)   │   │
│  └──────────┘  └──────────┘  └──────────┘   │
│                                              │
│              ┌──────────┐                    │
│              │  📋 规划  │                    │
│              │  (策略)   │                    │
│              └──────────┘                    │
└──────────────────────────────────────────────┘
```

### 组件1：🧠 LLM（大脑）

LLM 是 Agent 的"大脑"，负责：
- **理解**用户意图
- **推理**如何完成任务
- **决策**下一步应该做什么
- **生成**自然语言回答

```python
# 伪代码：LLM 做决策
def llm_decide(user_input, context):
    """LLM 分析输入，决定下一步行动"""
    prompt = f"""
    用户说：{user_input}
    当前上下文：{context}
    
    你可以使用以下工具：
    1. search(query) - 搜索信息
    2. calculate(expression) - 计算数学表达式
    3. send_email(to, content) - 发送邮件
    
    请决定下一步行动。
    """
    decision = llm.call(prompt)
    return decision  # 例如："我需要调用 search('北京天气')"
```

### 组件2：🔧 工具（手脚）

工具让 Agent 能够与外部世界交互：

| 工具类别 | 示例 | 作用 |
|---------|------|------|
| 信息检索 | 搜索引擎、数据库查询 | 获取实时信息 |
| 代码执行 | Python 解释器 | 运行计算/分析 |
| 文件操作 | 读写文件 | 处理文档数据 |
| API 调用 | 天气 API、邮件 API | 与外部服务交互 |
| 浏览器 | 网页浏览 | 获取网页信息 |

```python
# 工具定义示例
tools = {
    "search": {
        "description": "搜索互联网信息",
        "parameters": {"query": "搜索关键词"},
        "function": lambda query: web_search(query)
    },
    "calculate": {
        "description": "计算数学表达式",  
        "parameters": {"expression": "数学表达式"},
        "function": lambda expr: eval(expr)  # 仅为演示
    }
}
```

### 组件3：💾 记忆（经验）

记忆让 Agent 能够保持上下文：

```
┌─────────────────────────────────────────┐
│              Agent 记忆系统              │
│                                         │
│  短期记忆 (Short-term Memory)            │
│  ├── 当前对话历史                        │
│  └── 本次任务的中间结果                   │
│                                         │
│  长期记忆 (Long-term Memory)             │
│  ├── 用户偏好                            │
│  ├── 历史交互记录                        │
│  └── 学到的知识（向量数据库）              │
│                                         │
│  工作记忆 (Working Memory)               │
│  ├── 当前任务状态                        │
│  └── 待执行的计划步骤                     │
└─────────────────────────────────────────┘
```

### 组件4：📋 规划（策略）

规划能力让 Agent 能处理复杂任务：

```
用户："帮我写一篇关于 AI Agent 的博客"

Agent 的规划：
├── 步骤1：搜索 AI Agent 最新资料
├── 步骤2：整理信息，确定文章大纲
├── 步骤3：撰写各个章节
├── 步骤4：检查和修改
└── 步骤5：返回最终文章
```

---

## 2.3 主流 Agent 架构模式

### 模式1：ReAct（推理+行动）

最经典的 Agent 模式，交替进行推理和行动：

```
Thought: 用户想知道明天北京的天气，我需要搜索天气信息
Action:  search("北京明天天气")
Observation: 明天北京多云，最高温度25℃，最低温度15℃
Thought: 我已经获得了天气信息，可以回答用户了
Answer: 明天北京天气多云，气温15-25℃
```

### 模式2：Plan-and-Execute（规划-执行）

先制定完整计划，再逐步执行：

```
Plan:
1. 读取用户上传的 CSV 文件
2. 分析数据特征
3. 生成可视化图表
4. 写摘要报告

Execute:
→ Step 1: 调用文件读取工具... ✅
→ Step 2: 调用 Python 分析... ✅
→ Step 3: 调用绘图工具... ✅
→ Step 4: 生成报告文本... ✅
```

### 模式3：Multi-Agent（多智能体协作）

多个专门化的 Agent 协作完成任务：

```
┌─────────┐    ┌─────────┐    ┌─────────┐
│ 研究员   │    │  写手    │    │ 审稿人   │
│ Agent   │───→│ Agent   │───→│ Agent   │
│ 搜集资料 │    │ 撰写文章 │    │ 审核修改 │
└─────────┘    └─────────┘    └─────────┘
```

---

## 2.4 理解 Agent 的"决策链"

Agent 每一步的决策过程：

```python
"""
Agent 决策链的伪代码实现
"""

class SimpleAgentLoop:
    """Agent 核心循环的简化演示"""

    def __init__(self, llm, tools, max_steps=10):
        self.llm = llm           # 大脑
        self.tools = tools       # 工具箱
        self.memory = []         # 记忆
        self.max_steps = max_steps

    def run(self, user_input: str) -> str:
        """运行 Agent 主循环"""
        self.memory.append({"role": "user", "content": user_input})

        for step in range(self.max_steps):
            # 步骤1：思考 — LLM 决定下一步做什么
            decision = self.think()

            # 步骤2：判断 — 是否需要使用工具
            if decision.type == "final_answer":
                return decision.content

            # 步骤3：行动 — 执行工具调用
            tool_result = self.act(decision.tool, decision.args)

            # 步骤4：观察 — 将结果加入记忆
            self.observe(tool_result)

        return "抱歉，我无法在有限步骤内完成此任务。"

    def think(self):
        """让 LLM 分析当前状态并决策"""
        return self.llm.analyze(self.memory, self.tools)

    def act(self, tool_name, args):
        """执行工具调用"""
        return self.tools[tool_name].execute(**args)

    def observe(self, result):
        """记录观察结果到记忆"""
        self.memory.append({"role": "tool", "content": result})
```

---

## 2.5 动手实验：模拟一个 Agent 的决策过程

```python
"""
第2章示例：模拟 Agent 的思考-行动-观察循环
运行此文件可以看到 Agent 的决策过程
"""
```

实际的代码实现请参见本章的 [demo_agent_loop.py](./demo_agent_loop.py) 文件。

---

## 2.6 本章小结

```
本章关键知识点：

✅ Agent 工作循环：感知 → 思考 → 行动 → 观察 → 循环
✅ 四大核心组件：LLM（大脑）、工具（手脚）、记忆（经验）、规划（策略）
✅ 三种主流架构：ReAct、Plan-and-Execute、Multi-Agent
✅ Agent 的核心是"循环"：不断思考、行动、观察，直到完成任务
```

## ➡️ 下一章

[第3章：大语言模型基础](../chapter03_llm_fundamentals/README.md) — 了解 Agent 的"大脑"是如何工作的
