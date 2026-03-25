"""
第10章 - 知识库模块
用于 RAG 检索的知识库
"""
import numpy as np


# 内置知识库内容
BUILTIN_KNOWLEDGE = """
# AI Agent 技术百科

## 什么是 AI Agent
AI Agent（人工智能智能体）是一种能够自主感知环境、做出决策并采取行动来完成特定目标的 AI 系统。
与传统的聊天机器人不同，Agent 具备使用工具、记忆上下文和多步规划的能力。

## Agent 核心架构
一个完整的 Agent 由四部分组成：
1. LLM（大语言模型）作为"大脑"，负责理解和推理
2. 工具（Tools）作为"手脚"，负责与外部世界交互
3. 记忆（Memory）作为"经验"，存储对话历史和知识
4. 规划（Planning）作为"策略"，分解复杂任务为可执行步骤

## ReAct 模式
ReAct（Reasoning + Acting）是最经典的 Agent 模式。
核心理念：Agent 在每次行动前，先显式地说出自己的思考过程。
格式：Thought → Action → Observation → Thought → ... → Final Answer

## RAG 技术
RAG（Retrieval-Augmented Generation，检索增强生成）让 LLM 能够基于外部知识回答问题。
流程：文档切分 → 向量化 → 存储 → 用户提问 → 检索相关文档 → LLM 生成回答。

## 主流 Agent 框架
1. LangChain / LangGraph：最流行的 Agent 开发框架
2. CrewAI：专注多 Agent 协作
3. AutoGen：微软开源的多 Agent 框架
4. Dify：低代码 Agent 构建平台

## 多 Agent 系统
多个 Agent 各自扮演不同角色（如研究员、写手、审稿人），通过协作完成复杂任务。
协作模式包括：流水线模式、监督者模式、辩论模式。

## Function Calling
Function Calling 让 LLM 能够调用外部函数。
流程：用户输入 → LLM 决定调用哪个函数 → 程序执行函数 → 结果返回给 LLM → LLM 生成回答。
"""


class KnowledgeBase:
    """简单的 RAG 知识库"""

    def __init__(self, client, embedding_model: str = "text-embedding-3-small"):
        self.client = client
        self.embedding_model = embedding_model
        self.chunks = []
        self.embeddings = []

    def load(self, text: str = None):
        """加载知识库"""
        text = text or BUILTIN_KNOWLEDGE
        self.chunks = self._split(text)
        for chunk in self.chunks:
            emb = self._embed(chunk)
            self.embeddings.append(emb)

    def _split(self, text: str) -> list[str]:
        """按段落切分"""
        paragraphs = text.strip().split("\n\n")
        chunks = []
        current = ""
        for p in paragraphs:
            p = p.strip()
            if not p:
                continue
            if len(current) + len(p) < 400:
                current += "\n\n" + p if current else p
            else:
                if current:
                    chunks.append(current)
                current = p
        if current:
            chunks.append(current)
        return chunks

    def _embed(self, text: str) -> list[float]:
        """获取嵌入向量"""
        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=text,
        )
        return response.data[0].embedding

    def query(self, question: str, top_k: int = 2) -> str:
        """检索相关内容"""
        if not self.embeddings:
            return "知识库为空"

        q_emb = np.array(self._embed(question))
        sims = []
        for emb in self.embeddings:
            emb = np.array(emb)
            sim = np.dot(q_emb, emb) / (np.linalg.norm(q_emb) * np.linalg.norm(emb))
            sims.append(sim)

        top_idx = np.argsort(sims)[-top_k:][::-1]
        results = [self.chunks[i] for i in top_idx]
        return "\n\n---\n\n".join(results)
