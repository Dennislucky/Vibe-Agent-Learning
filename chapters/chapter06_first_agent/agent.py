"""
第6章 - Agent 核心实现
一个完整的、可交互的 AI Agent
"""
import json
import sys

sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name
from tools import TOOL_SCHEMAS, TOOL_FUNCTIONS


class SimpleAgent:
    """
    一个完整的 AI Agent 实现

    核心功能：
    1. 自然语言对话
    2. 自动选择和调用工具
    3. 对话历史记忆
    4. 支持多次工具调用
    """

    def __init__(self, system_prompt: str = None):
        self.client = get_openai_client()
        self.model = get_model_name()
        self.tools = TOOL_SCHEMAS
        self.tool_functions = TOOL_FUNCTIONS

        # 默认 system prompt
        if system_prompt is None:
            system_prompt = (
                "你是一个智能个人助手。你可以帮助用户：\n"
                "1. 查询城市天气\n"
                "2. 进行数学计算\n"
                "3. 搜索技术知识\n"
                "4. 查看当前时间\n\n"
                "请友好、简洁地回答用户的问题。如果需要使用工具，请直接调用。"
            )

        # 对话记忆
        self.memory = [{"role": "system", "content": system_prompt}]

    def chat(self, user_input: str) -> str:
        """
        处理用户输入并返回回答

        流程：
        1. 用户输入 → 加入记忆
        2. 调用 LLM → 可能返回工具调用或直接回答
        3. 如果有工具调用 → 执行工具 → 将结果返回给 LLM → 循环
        4. LLM 生成最终回答 → 加入记忆 → 返回
        """
        # 加入用户消息
        self.memory.append({"role": "user", "content": user_input})

        # 调用 LLM
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.memory,
            tools=self.tools,
            tool_choice="auto",
            temperature=0.3,
        )

        message = response.choices[0].message

        # 处理可能的多次工具调用
        max_iterations = 5  # 防止无限循环
        iteration = 0

        while message.tool_calls and iteration < max_iterations:
            iteration += 1

            # 保存 LLM 的工具调用消息
            self.memory.append(message)

            # 执行每个工具调用
            for tool_call in message.tool_calls:
                func_name = tool_call.function.name
                func_args = json.loads(tool_call.function.arguments)

                # 打印工具调用信息
                args_str = json.dumps(func_args, ensure_ascii=False)
                print(f"  🔧 调用工具: {func_name}({args_str})")

                # 执行工具
                if func_name in self.tool_functions:
                    result = self.tool_functions[func_name](**func_args)
                else:
                    result = f"未知工具: {func_name}"

                print(f"  📋 结果: {result}")

                # 将工具结果添加到消息历史
                self.memory.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                })

            # 再次调用 LLM
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.memory,
                tools=self.tools,
                tool_choice="auto",
                temperature=0.3,
            )
            message = response.choices[0].message

        # 获取最终回答
        answer = message.content or "（Agent 无法生成回答）"

        # 保存到记忆
        self.memory.append({"role": "assistant", "content": answer})

        return answer

    def reset(self):
        """重置对话历史，只保留 system prompt"""
        self.memory = [self.memory[0]]
        print("  💭 对话已重置")

    def show_memory(self):
        """显示当前对话历史"""
        print("\n  📝 对话历史：")
        for i, msg in enumerate(self.memory):
            role = msg["role"]
            content = msg.get("content", "")
            if role == "system":
                print(f"  [{i}] 🔧 System: {content[:50]}...")
            elif role == "user":
                print(f"  [{i}] 👤 User: {content}")
            elif role == "assistant":
                print(f"  [{i}] 🤖 Assistant: {content[:80]}...")
            elif role == "tool":
                print(f"  [{i}] 📋 Tool: {content[:80]}...")
        print()
