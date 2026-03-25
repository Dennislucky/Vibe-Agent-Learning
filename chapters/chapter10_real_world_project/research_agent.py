"""
第10章 - 研究助手 Agent 核心逻辑
综合运用：Function Calling + 记忆 + RAG
"""
import json
import sys

sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name
from tools import TOOL_SCHEMAS, TOOL_FUNCTIONS
from knowledge_base import KnowledgeBase


class ResearchAgent:
    """
    智能研究助手 Agent

    综合能力：
    - Function Calling 工具调用（搜索、计算、写作、天气）
    - RAG 知识库检索
    - 多轮对话记忆
    """

    def __init__(self):
        self.client = get_openai_client()
        self.model = get_model_name()

        # 知识库（RAG）
        self.kb = KnowledgeBase(self.client)

        # 对话记忆
        self.memory = [
            {
                "role": "system",
                "content": (
                    "你是一个智能研究助手，帮助用户进行信息搜索、知识问答、内容写作和数据计算。\n\n"
                    "你的能力：\n"
                    "1. 搜索技术信息（search 工具）\n"
                    "2. 数学计算（calculate 工具）\n"
                    "3. 查看时间（get_time 工具）\n"
                    "4. 撰写内容（write_content 工具）\n"
                    "5. 查询天气（get_weather 工具）\n"
                    "6. 查询知识库（rag_query 工具）\n\n"
                    "回答要求：简洁、准确、有条理。根据需要选择合适的工具。"
                ),
            }
        ]

        # 扩展工具 Schema（加入 RAG 查询）
        self.tool_schemas = TOOL_SCHEMAS + [
            {
                "type": "function",
                "function": {
                    "name": "rag_query",
                    "description": "从内置知识库中检索 AI Agent 相关的专业知识",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {
                                "type": "string",
                                "description": "要查询的问题",
                            }
                        },
                        "required": ["question"],
                    },
                },
            }
        ]

        # 工具函数映射
        self.tool_functions = {**TOOL_FUNCTIONS}

    def initialize(self):
        """初始化（加载知识库）"""
        print("  📚 正在加载知识库...")
        self.kb.load()
        # 注册 RAG 查询工具
        self.tool_functions["rag_query"] = lambda question: self.kb.query(question)
        print(f"  ✅ 知识库加载完成（{len(self.kb.chunks)} 个文档块）\n")

    def chat(self, user_input: str) -> str:
        """处理用户输入"""
        self.memory.append({"role": "user", "content": user_input})

        # 调用 LLM
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.memory,
            tools=self.tool_schemas,
            tool_choice="auto",
            temperature=0.3,
        )

        message = response.choices[0].message

        # 工具调用循环
        max_iter = 5
        iteration = 0
        while message.tool_calls and iteration < max_iter:
            iteration += 1
            self.memory.append(message)

            for tool_call in message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                args_str = json.dumps(func_args, ensure_ascii=False)
                print(f"  🔧 {func_name}({args_str})")

                if func_name in self.tool_functions:
                    result = self.tool_functions[func_name](**func_args)
                else:
                    result = f"未知工具: {func_name}"

                # 截断过长的结果
                if len(str(result)) > 500:
                    result = str(result)[:500] + "..."

                print(f"  📋 {str(result)[:100]}{'...' if len(str(result)) > 100 else ''}")

                self.memory.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                })

            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.memory,
                tools=self.tool_schemas,
                tool_choice="auto",
                temperature=0.3,
            )
            message = response.choices[0].message

        answer = message.content or "（无法生成回答）"
        self.memory.append({"role": "assistant", "content": answer})

        # 记忆管理：保持最近 20 轮对话
        max_messages = 42  # system(1) + 20轮 * 2 + 余量
        if len(self.memory) > max_messages:
            self.memory = [self.memory[0]] + self.memory[-(max_messages - 1):]

        return answer

    def reset(self):
        """重置对话"""
        self.memory = [self.memory[0]]
