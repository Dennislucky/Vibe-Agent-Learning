# 第8章：多 Agent 协作系统

## 📖 本章目标

学完本章，你将能够：
- 理解多 Agent 系统的设计模式
- 实现 Agent 之间的通信和协作
- 构建一个"研究员+写手+审稿人"的多 Agent 写作系统
- 了解 LangGraph 的基本使用

---

## 8.1 为什么需要多 Agent？

单个 Agent 的局限：

```
单 Agent 处理复杂任务：
"帮我调研 AI Agent 的最新进展，写一篇 2000 字的技术博客"

→ 一个 Agent 要同时扮演：研究员 + 写手 + 审稿人
→ 容易"角色混乱"，比如搜集资料时就开始写作
→ 复杂任务的质量不稳定
```

```
多 Agent 分工合作：

┌──────────┐     ┌──────────┐     ┌──────────┐
│ 🔍 研究员 │ ──→ │ ✍️ 写手   │ ──→ │ 📋 审稿人 │
│           │     │          │     │           │
│ 负责搜集  │     │ 负责写作  │     │ 负责审核   │
│ 整理资料  │     │ 组织文章  │     │ 提出修改   │
└──────────┘     └──────────┘     └──────────┘

→ 每个 Agent 专注自己的角色
→ 像一个团队一样协作
→ 输出质量更高、更稳定
```

---

## 8.2 多 Agent 协作模式

### 模式1：顺序流水线（Pipeline）

```
Agent A → Agent B → Agent C → 最终结果
研究员  →  写手   →  审稿人  → 文章
```

适合：有明确先后顺序的任务

### 模式2：监督者模式（Supervisor）

```
        ┌──────────┐
        │ 👑 监督者 │  ← 分配任务、协调
        └─┬──┬──┬──┘
          │  │  │
     ┌────┘  │  └────┐
     ▼       ▼       ▼
  Agent A  Agent B  Agent C
```

适合：需要动态分配任务的场景

### 模式3：辩论模式（Debate）

```
Agent A ←──→ Agent B
正方         反方
       └─→ Agent C（裁判）
```

适合：需要多角度分析的决策场景

---

## 8.3 实现：顺序流水线多 Agent 系统

我们构建一个博客写作系统：

```
用户: "帮我写一篇关于 AI Agent 的博客"
          │
          ▼
┌─────────────────┐
│  🔍 研究员 Agent │  搜集相关资料
└────────┬────────┘
          │ 传递资料
          ▼
┌─────────────────┐
│  ✍️ 写手 Agent   │  根据资料撰写文章
└────────┬────────┘
          │ 传递初稿
          ▼
┌─────────────────┐
│  📋 审稿人 Agent │  审核并给出修改建议
└────────┬────────┘
          │
          ▼
      最终文章
```

### 核心代码结构

```python
class MultiAgentSystem:
    def __init__(self):
        self.researcher = Agent(role="研究员", ...)
        self.writer = Agent(role="写手", ...)
        self.reviewer = Agent(role="审稿人", ...)

    def run(self, topic: str) -> str:
        # 阶段1: 研究
        research = self.researcher.run(f"搜集关于 {topic} 的资料")

        # 阶段2: 写作
        draft = self.writer.run(f"基于以下资料写文章:\n{research}")

        # 阶段3: 审核
        review = self.reviewer.run(f"审核以下文章:\n{draft}")

        return {"research": research, "draft": draft, "review": review}
```

---

## 8.4 实现：监督者模式

监督者根据任务类型，动态选择最合适的 Agent 来处理：

```python
class SupervisorAgent:
    """监督者 Agent：分析任务并分配给合适的 Agent"""

    def __init__(self):
        self.agents = {
            "researcher": ResearcherAgent(),
            "writer": WriterAgent(),
            "coder": CoderAgent(),
        }

    def run(self, task: str) -> str:
        # 让 LLM 决定分配给哪个 Agent
        assignment = self.decide(task)

        # 执行
        result = self.agents[assignment].run(task)
        return result
```

---

## 8.5 Agent 间通信

Agent 之间需要传递信息，主要有两种方式：

### 方式1：直接传递（简单）

```python
# Agent A 的输出直接作为 Agent B 的输入
result_a = agent_a.run(input)
result_b = agent_b.run(result_a)  # 直接传递
```

### 方式2：共享状态（灵活）

```python
# 所有 Agent 共享一个可读写的状态对象
class SharedState:
    def __init__(self):
        self.data = {}

    def set(self, key, value):
        self.data[key] = value

    def get(self, key):
        return self.data.get(key)

state = SharedState()
agent_a.run(state)  # Agent A 写入研究资料
agent_b.run(state)  # Agent B 读取资料并写入文章
agent_c.run(state)  # Agent C 读取文章并写入审核意见
```

---

## 8.6 运行示例

```bash
cd chapters/chapter08_multi_agent
python multi_agent.py
```

输出示例：

```
📝 多 Agent 博客写作系统
━━━━━━━━━━━━━━━━━━━━━━

主题: AI Agent 的未来发展

🔍 [研究员] 正在搜集资料...
  ✅ 搜集到 5 条相关资料

✍️  [写手] 正在撰写文章...
  ✅ 初稿完成（约 800 字）

📋 [审稿人] 正在审核文章...
  ✅ 审核完成，评分 8/10

📄 最终输出:
------ 文章 ------
（文章内容）
------ 审核意见 ------
（审核意见）
```

---

## 8.7 本章小结

```
本章关键知识点：

✅ 多 Agent 系统通过分工协作提升复杂任务的质量
✅ 三种协作模式：流水线、监督者、辩论
✅ Agent 间通信：直接传递 或 共享状态
✅ 每个 Agent 有独立的角色设定（System Prompt）
✅ 多 Agent 适合：写作、分析、决策等复杂任务
```

## ➡️ 下一章

[第9章：RAG Agent](../chapter09_rag_agent/README.md) — 让 Agent 拥有专属知识库
