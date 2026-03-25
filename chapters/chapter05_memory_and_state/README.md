# 第5章：记忆与状态管理

## 📖 本章目标

学完本章，你将能够：
- 理解 Agent 记忆系统的分类和作用
- 实现对话历史管理（短期记忆）
- 使用向量数据库实现长期记忆
- 掌握记忆的检索和压缩策略

---

## 5.1 为什么 Agent 需要记忆？

LLM 本身是**无状态的** — 每次调用都是独立的，它不记得之前说过什么。

```
# 无记忆的 LLM
用户: 我叫小明
LLM: 你好，小明！

用户: 我叫什么？
LLM: 我不知道你叫什么。😅   ← 因为不记得上一轮对话
```

```
# 有记忆的 Agent
用户: 我叫小明
Agent: 你好，小明！[记忆: 用户名='小明']

用户: 我叫什么？
Agent: 你叫小明。✅   ← 从记忆中检索
```

---

## 5.2 Agent 记忆的三个层次

```
┌──────────────────────────────────────────────────┐
│               Agent 记忆系统                      │
│                                                  │
│  ┌──────────────────────────────────────────┐    │
│  │  💬 短期记忆 (Short-term / Buffer)       │    │
│  │  • 当前对话的消息历史                      │    │
│  │  • 本次交互的上下文                        │    │
│  │  • 生命周期：单次会话                      │    │
│  └──────────────────────────────────────────┘    │
│                                                  │
│  ┌──────────────────────────────────────────┐    │
│  │  📝 工作记忆 (Working Memory)            │    │
│  │  • 当前任务的执行状态                      │    │
│  │  • 中间步骤的结果                          │    │
│  │  • 生命周期：单次任务                      │    │
│  └──────────────────────────────────────────┘    │
│                                                  │
│  ┌──────────────────────────────────────────┐    │
│  │  🧠 长期记忆 (Long-term Memory)          │    │
│  │  • 用户偏好和个人信息                      │    │
│  │  • 历史交互摘要                           │    │
│  │  • 外部知识库                              │    │
│  │  • 生命周期：持久化存储                    │    │
│  └──────────────────────────────────────────┘    │
└──────────────────────────────────────────────────┘
```

---

## 5.3 短期记忆：对话历史管理

### 基本实现

```python
class ConversationMemory:
    """最简单的对话记忆：保存所有消息"""

    def __init__(self, system_prompt: str = "你是一个有用的助手。"):
        self.messages = [{"role": "system", "content": system_prompt}]

    def add_user_message(self, content: str):
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str):
        self.messages.append({"role": "assistant", "content": content})

    def get_messages(self) -> list:
        return self.messages.copy()

    def clear(self):
        """清除历史，只保留 system prompt"""
        self.messages = [self.messages[0]]
```

### 问题：上下文窗口溢出

当对话很长时，消息历史可能超过 LLM 的上下文窗口限制：

```
上下文窗口：128K tokens

消息历史：第1轮...第2轮...第3轮...（不断增长）
                                    ↓
         ⚠️ 超过 128K tokens → 报错！
```

### 解决方案1：滑动窗口

```python
class SlidingWindowMemory:
    """滑动窗口记忆：只保留最近 N 轮对话"""

    def __init__(self, system_prompt: str, max_turns: int = 10):
        self.system_prompt = {"role": "system", "content": system_prompt}
        self.history = []
        self.max_turns = max_turns

    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
        # 每轮对话包含 user + assistant = 2条消息
        max_messages = self.max_turns * 2
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]

    def get_messages(self) -> list:
        return [self.system_prompt] + self.history
```

### 解决方案2：摘要记忆

```python
class SummaryMemory:
    """摘要记忆：将旧对话压缩为摘要"""

    def __init__(self, system_prompt: str, llm_client, model: str):
        self.system_prompt = {"role": "system", "content": system_prompt}
        self.summary = ""      # 历史摘要
        self.recent = []       # 最近几轮对话
        self.max_recent = 6    # 最近保留的消息数
        self.client = llm_client
        self.model = model

    def add_message(self, role: str, content: str):
        self.recent.append({"role": role, "content": content})

        # 当最近消息过多时，将旧消息压缩为摘要
        if len(self.recent) > self.max_recent:
            old_messages = self.recent[:2]  # 取最老的一轮对话
            self.recent = self.recent[2:]   # 保留较新的

            # 使用 LLM 压缩为摘要
            self.summary = self._compress(old_messages)

    def _compress(self, messages: list) -> str:
        """用 LLM 将对话压缩为摘要"""
        content = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{
                "role": "user",
                "content": f"请将以下对话压缩为一句话摘要：\n{content}\n\n之前的摘要：{self.summary}"
            }],
            temperature=0,
        )
        return response.choices[0].message.content

    def get_messages(self) -> list:
        messages = [self.system_prompt]
        if self.summary:
            messages.append({
                "role": "system",
                "content": f"之前的对话摘要：{self.summary}"
            })
        messages.extend(self.recent)
        return messages
```

---

## 5.4 长期记忆：向量数据库

### 什么是向量数据库？

向量数据库用来存储和检索"语义信息"：

```
传统数据库：精确匹配
  搜索 "Python" → 只能找到包含 "Python" 的记录

向量数据库：语义匹配
  搜索 "Python" → 能找到 "Python", "蟒蛇语言", "编程语言" 等语义相关的记录
```

### 工作原理

```
                   Embedding（嵌入）
文本 ──────────────────────────────→ 向量（数字数组）
"我喜欢Python"                      [0.12, -0.34, 0.56, ...]

存储:
"Python教程"    → [0.10, -0.32, 0.55, ...]
"做饭方法"      → [0.80, 0.40, -0.20, ...]
"Java编程"      → [0.15, -0.30, 0.50, ...]

查询 "Python" → [0.12, -0.34, 0.56, ...]
                    ↓ 计算余弦相似度
            "Python教程" 相似度=0.98  ← 最相关！
            "Java编程"   相似度=0.85
            "做饭方法"   相似度=0.10  ← 不相关
```

### 使用 FAISS 实现简单的向量记忆

```python
"""
使用 FAISS 实现 Agent 的长期记忆
"""
import numpy as np

class VectorMemory:
    """基于向量搜索的长期记忆"""

    def __init__(self, client, model="text-embedding-3-small"):
        self.client = client
        self.embedding_model = model
        self.texts = []        # 存储原始文本
        self.vectors = []      # 存储向量

    def _get_embedding(self, text: str) -> list:
        """获取文本的向量表示"""
        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=text,
        )
        return response.data[0].embedding

    def add(self, text: str):
        """添加一条记忆"""
        embedding = self._get_embedding(text)
        self.texts.append(text)
        self.vectors.append(embedding)

    def search(self, query: str, top_k: int = 3) -> list[str]:
        """搜索最相关的记忆"""
        if not self.vectors:
            return []

        query_vec = np.array(self._get_embedding(query))
        similarities = []

        for vec in self.vectors:
            vec = np.array(vec)
            # 余弦相似度
            sim = np.dot(query_vec, vec) / (np.linalg.norm(query_vec) * np.linalg.norm(vec))
            similarities.append(sim)

        # 返回最相似的 top_k 个
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        return [self.texts[i] for i in top_indices]
```

---

## 5.5 工作记忆：任务状态管理

Agent 执行复杂任务时，需要跟踪当前进度：

```python
class WorkingMemory:
    """工作记忆：跟踪当前任务的执行状态"""

    def __init__(self):
        self.current_task = None
        self.plan = []           # 计划的步骤
        self.completed_steps = [] # 已完成的步骤
        self.intermediate_results = {}  # 中间结果

    def set_task(self, task: str, plan: list[str]):
        """设置当前任务和执行计划"""
        self.current_task = task
        self.plan = plan
        self.completed_steps = []
        self.intermediate_results = {}

    def complete_step(self, step: str, result: str):
        """标记一个步骤完成"""
        self.completed_steps.append(step)
        self.intermediate_results[step] = result

    def get_status(self) -> str:
        """获取当前状态摘要"""
        total = len(self.plan)
        done = len(self.completed_steps)
        remaining = [s for s in self.plan if s not in self.completed_steps]
        return (
            f"任务：{self.current_task}\n"
            f"进度：{done}/{total}\n"
            f"已完成：{self.completed_steps}\n"
            f"待执行：{remaining}"
        )

    @property
    def is_complete(self) -> bool:
        return len(self.completed_steps) >= len(self.plan)
```

---

## 5.6 完整的记忆系统

将三种记忆组合在一起：

```python
class AgentMemory:
    """Agent 完整记忆系统"""

    def __init__(self, system_prompt: str):
        self.conversation = SlidingWindowMemory(system_prompt, max_turns=10)
        self.working = WorkingMemory()
        self.facts = {}  # 简单的事实记忆(key-value)

    def remember_fact(self, key: str, value: str):
        """记住一个事实"""
        self.facts[key] = value

    def recall_fact(self, key: str) -> str:
        """回忆一个事实"""
        return self.facts.get(key, None)

    def get_context(self) -> str:
        """获取完整上下文，用于传给 LLM"""
        context_parts = []

        # 已知事实
        if self.facts:
            facts_str = "\n".join(f"- {k}: {v}" for k, v in self.facts.items())
            context_parts.append(f"已知信息：\n{facts_str}")

        # 当前任务状态
        if self.working.current_task:
            context_parts.append(self.working.get_status())

        return "\n\n".join(context_parts)
```

---

## 5.7 动手实践

完整可运行代码请参见 [demo_memory.py](./demo_memory.py)。

---

## 5.8 本章小结

```
本章关键知识点：

✅ LLM 无状态，记忆需要自己实现
✅ 短期记忆：对话历史管理（滑动窗口 / 摘要压缩）
✅ 长期记忆：向量数据库存储和语义检索
✅ 工作记忆：任务执行状态跟踪
✅ 记忆系统设计要平衡：信息完整性 vs 上下文窗口限制
```

---

**🎉 恭喜你完成理论篇！现在你已经理解了 Agent 的核心原理。接下来进入实战篇！**

## ➡️ 下一章

[第6章：构建你的第一个 Agent](../chapter06_first_agent/README.md) — 动手搭建一个完整的 Agent！
