# 第9章：RAG 增强 Agent

## 📖 本章目标

学完本章，你将能够：
- 理解 RAG（检索增强生成）的原理
- 使用向量数据库存储和检索知识
- 构建一个能基于私有知识库回答问题的 Agent
- 实现完整的"文档加载 → 切分 → 嵌入 → 检索 → 回答"流程

---

## 9.1 为什么需要 RAG？

LLM 有两个核心问题：

```
问题1：知识截止
  LLM 的训练数据有截止日期，不知道最新信息

问题2：缺乏私有知识
  LLM 不知道你公司的文档、产品手册、内部规范
```

**RAG 的解决方案：让 LLM 在回答前，先从知识库中检索相关信息。**

```
┌──────────────────────────────────────────────────┐
│                 RAG 工作流程                      │
│                                                  │
│  用户问题: "我们公司的退款政策是什么？"            │
│       │                                          │
│       ▼                                          │
│  ┌──────────┐    相似度搜索    ┌──────────────┐  │
│  │ 问题向量  │ ──────────→    │   知识库      │  │
│  └──────────┘                │ 📄 退款政策.md │  │
│       │                     │ 📄 用户手册.md │  │
│       │                     │ 📄 FAQ.md     │  │
│       │ 检索到相关文档        └──────────────┘  │
│       ▼                                          │
│  ┌──────────────────────────┐                    │
│  │ LLM + 检索到的上下文      │                    │
│  │ "根据公司退款政策文档：   │                    │
│  │  30天内可全额退款..."     │                    │
│  └──────────────────────────┘                    │
└──────────────────────────────────────────────────┘
```

---

## 9.2 RAG 的完整流程

### 阶段1：索引（离线）— 预处理知识库

```
文档 → 切分 → 嵌入 → 存入向量数据库

1. 加载文档（PDF、Markdown、TXT 等）
2. 切分为小块（Chunk），每块 200-500 字
3. 每块通过 Embedding 模型转为向量
4. 存入向量数据库（FAISS、Chroma 等）
```

### 阶段2：检索+生成（在线）— 回答问题

```
用户问题 → 嵌入 → 向量搜索 → 获取相关文档块 → 传给 LLM → 生成回答

1. 将用户问题转为向量
2. 在向量数据库中搜索最相似的文档块
3. 将检索到的文档块作为上下文，与问题一起传给 LLM
4. LLM 基于上下文生成回答
```

---

## 9.3 核心代码实现

### 文档切分

```python
def split_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    将文本切分为重叠的小块

    为什么要重叠？—— 防止关键信息被切断
    
    原文: [A B C D E F G H I J]
    切分: [A B C D E] [D E F G H] [G H I J]
                 ^^^重叠^^^   ^^^重叠^^^
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks
```

### 向量存储和检索

```python
class SimpleVectorStore:
    """简单的向量存储（使用 NumPy 实现，生产环境请用 FAISS/Chroma）"""

    def __init__(self, client):
        self.client = client
        self.chunks = []       # 原始文本块
        self.embeddings = []   # 向量

    def add_texts(self, texts: list[str]):
        """批量添加文本"""
        for text in texts:
            embedding = self._embed(text)
            self.chunks.append(text)
            self.embeddings.append(embedding)

    def search(self, query: str, top_k: int = 3) -> list[str]:
        """搜索最相关的文本块"""
        query_embedding = self._embed(query)
        # 计算相似度，返回最相关的 top_k 个
        ...

    def _embed(self, text: str) -> list[float]:
        """获取文本的向量表示"""
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text,
        )
        return response.data[0].embedding
```

### RAG Agent

```python
class RAGAgent:
    """结合知识库的检索增强 Agent"""

    def __init__(self, vector_store, client, model):
        self.store = vector_store
        self.client = client  
        self.model = model

    def ask(self, question: str) -> str:
        # 1. 检索相关文档
        relevant_docs = self.store.search(question, top_k=3)
        context = "\n\n".join(relevant_docs)

        # 2. 构建 Prompt
        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个知识库助手。请根据提供的参考文档回答问题。\n"
                    "如果文档中没有相关信息，请说'文档中未找到相关信息'。\n"
                    "不要编造信息。"
                )
            },
            {
                "role": "user",
                "content": f"参考文档：\n{context}\n\n问题：{question}"
            }
        ]

        # 3. 调用 LLM 生成回答
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0,
        )
        return response.choices[0].message.content
```

---

## 9.4 实战：构建一个公司 FAQ Agent

```bash
cd chapters/chapter09_rag_agent
python rag_agent.py
```

演示效果：

```
📚 RAG Agent - 公司知识库助手
━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📥 正在加载知识库...
  ✅ 加载了 12 个文档块

你: 退款政策是什么？
🔍 检索到 3 个相关文档块
🤖: 根据公司政策，购买后 30 天内可以申请全额退款...

你: 如何联系技术支持？
🔍 检索到 3 个相关文档块
🤖: 您可以通过以下方式联系技术支持：1. 邮箱...
```

---

## 9.5 RAG 优化策略

| 策略 | 说明 | 效果 |
|------|------|------|
| 调整 chunk_size | 更大的块保留更多上下文 | 减少信息丢失 |
| 增加 overlap | 更多重叠防止信息切断 | 提高检索准确性 |
| 混合检索 | 结合关键词搜索和语义搜索 | 更全面的检索 |
| Re-ranking | 对检索结果重新排序 | 提升相关性 |
| 查询扩展 | 改写/扩展用户查询 | 更多相关结果 |

---

## 9.6 本章小结

```
本章关键知识点：

✅ RAG = 检索增强生成，让 LLM 基于外部知识回答
✅ 完整流程：文档切分 → 向量化 → 存储 → 检索 → 生成
✅ Embedding 将文本转为向量，用于语义相似度搜索
✅ 向量数据库（FAISS/Chroma）高效存储和检索向量
✅ RAG 适合：私有知识库问答、文档助手、客服系统
```

## ➡️ 下一章

[第10章：综合实战项目](../chapter10_real_world_project/README.md) — 用所学知识构建一个完整应用
