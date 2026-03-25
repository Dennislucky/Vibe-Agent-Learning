# 🤖 AI Agent 从零到一：完整教程

> 一份面向初学者的 AI Agent 教程，从理论到实战，手把手带你构建自己的智能体。

## 📋 教程概览

本教程分为 **理论篇**（第1-5章）和 **实战篇**（第6-10章），循序渐进地帮助你理解并掌握 AI Agent 开发。

### 🎯 适合人群
- 有基本 Python 编程基础
- 对 AI / LLM 感兴趣的开发者
- 想要构建自己的 AI Agent 的初学者

### 🛠️ 技术栈
- Python 3.10+
- OpenAI API（或兼容 API）
- LangChain / LangGraph
- FAISS（向量数据库）

---

## 📚 目录

### 第一部分：理论篇 — 理解 AI Agent

| 章节 | 标题 | 内容简介 |
|------|------|----------|
| [第1章](./chapters/chapter01_what_is_agent/README.md) | 什么是 AI Agent？ | Agent 的定义、与传统 AI 的区别、应用场景 |
| [第2章](./chapters/chapter02_agent_core_concepts/README.md) | Agent 核心概念 | 感知-思考-行动循环、Agent 架构模式 |
| [第3章](./chapters/chapter03_llm_fundamentals/README.md) | 大语言模型基础 | LLM 原理、Prompt Engineering、API 调用 |
| [第4章](./chapters/chapter04_tool_use/README.md) | 工具使用与函数调用 | Function Calling、工具定义、外部能力扩展 |
| [第5章](./chapters/chapter05_memory_and_state/README.md) | 记忆与状态管理 | 短期记忆、长期记忆、对话历史管理 |

### 第二部分：实战篇 — 构建 AI Agent

| 章节 | 标题 | 内容简介 |
|------|------|----------|
| [第6章](./chapters/chapter06_first_agent/README.md) | 构建你的第一个 Agent | 从零搭建一个能对话、能使用工具的 Agent |
| [第7章](./chapters/chapter07_react_agent/README.md) | ReAct 模式 Agent | 推理+行动：让 Agent 学会"思考" |
| [第8章](./chapters/chapter08_multi_agent/README.md) | 多 Agent 协作系统 | 多个 Agent 分工合作，解决复杂任务 |
| [第9章](./chapters/chapter09_rag_agent/README.md) | RAG 增强 Agent | 结合知识库的检索增强生成 Agent |
| [第10章](./chapters/chapter10_real_world_project/README.md) | 综合实战项目 | 构建一个完整的 AI 助手应用 |

---

## 🚀 快速开始

```bash
# 1. 克隆项目
git clone <repo-url>
cd Vibe-Agent-Learning

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置 API Key
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key

# 5. 开始学习
# 从 chapters/chapter01_what_is_agent/ 开始
```

---

## 📁 项目结构

```
Vibe-Agent-Learning/
├── README.md                          # 本文件
├── requirements.txt                   # Python 依赖
├── .env.example                       # 环境变量模板
├── chapters/                          # 教程章节
│   ├── chapter01_what_is_agent/       # 第1章：什么是 AI Agent
│   ├── chapter02_agent_core_concepts/ # 第2章：核心概念
│   ├── chapter03_llm_fundamentals/    # 第3章：LLM 基础
│   ├── chapter04_tool_use/            # 第4章：工具使用
│   ├── chapter05_memory_and_state/    # 第5章：记忆与状态
│   ├── chapter06_first_agent/         # 第6章：第一个 Agent
│   ├── chapter07_react_agent/         # 第7章：ReAct Agent
│   ├── chapter08_multi_agent/         # 第8章：多 Agent 系统
│   ├── chapter09_rag_agent/           # 第9章：RAG Agent
│   └── chapter10_real_world_project/  # 第10章：综合项目
└── utils/                             # 公共工具函数
```

---

## 📖 学习建议

1. **按顺序学习**：理论篇为实战篇打基础，建议按章节顺序学习
2. **动手实践**：每章都有可运行的代码示例，请亲自运行并修改
3. **理解原理**：不要只是复制代码，要理解每一行代码背后的原理
4. **做好笔记**：在学习中记录自己的理解和疑问

---

*开始你的 AI Agent 学习之旅吧！* 🚀
