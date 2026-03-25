"""
第7章 - ReAct Agent 手动实现
展示如何通过 Prompt 工程让 LLM 按 Thought/Action/Observation 格式推理
"""
import json
import re
import sys
import datetime

sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name


# ============================================
# 工具定义
# ============================================

def get_weather(city: str) -> str:
    """查询城市天气"""
    data = {
        "北京": "晴天，气温 18-26℃",
        "上海": "多云，气温 20-28℃",
        "深圳": "阵雨，气温 24-30℃",
        "杭州": "晴，气温 19-27℃",
    }
    return data.get(city, f"暂无 {city} 的天气数据")


def calculate(expression: str) -> str:
    """安全计算数学表达式"""
    allowed = set("0123456789+-*/.() ")
    if not all(c in allowed for c in expression):
        return "错误：包含不允许的字符"
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"计算错误：{e}"


def search(query: str) -> str:
    """搜索知识"""
    knowledge = {
        "苹果公司": "苹果公司（Apple Inc.）市值约 3.4 万亿美元，总部位于加州库比蒂诺",
        "微软": "微软（Microsoft）市值约 3.1 万亿美元，总部位于华盛顿雷德蒙德",
        "python": "Python 是一种高级编程语言，最新版本 3.12，由 Guido van Rossum 创建",
        "ai agent": "AI Agent 是能自主感知、推理、行动的智能系统",
    }
    for key, value in knowledge.items():
        if key in query.lower():
            return value
    return f"未找到关于 '{query}' 的信息"


def get_time() -> str:
    """获取当前时间"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


TOOLS = {
    "get_weather": {"func": get_weather, "desc": "获取城市天气，参数: {\"city\": \"城市名\"}"},
    "calculate": {"func": calculate, "desc": "数学计算，参数: {\"expression\": \"表达式\"}"},
    "search": {"func": search, "desc": "搜索知识信息，参数: {\"query\": \"关键词\"}"},
    "get_time": {"func": get_time, "desc": "获取当前时间，无需参数"},
}


# ============================================
# ReAct Agent 核心
# ============================================

REACT_PROMPT = """你是一个智能助手，使用 ReAct（推理+行动）模式来回答问题。

可用工具：
{tools_desc}

请严格按以下格式回答（每次只输出一个 Thought + Action）：

Thought: <你的思考过程，分析需要做什么>
Action: <工具名称>
Action Input: <参数，JSON 格式>

当你有足够信息回答用户问题时，使用：

Thought: <总结你的发现>
Final Answer: <给用户的最终回答>

规则：
1. 每次只执行一个 Action，然后等待 Observation
2. 不要自己编造 Observation 结果
3. 仔细分析 Observation 后再决定下一步
"""


class ReActAgent:
    """手动实现的 ReAct Agent"""

    def __init__(self):
        self.client = get_openai_client()
        self.model = get_model_name()
        self.max_steps = 8

    def _build_system_prompt(self) -> str:
        tools_desc = "\n".join(
            f"  - {name}: {info['desc']}" for name, info in TOOLS.items()
        )
        return REACT_PROMPT.format(tools_desc=tools_desc)

    def _parse_action(self, text: str):
        """从 LLM 输出中解析 Action 和 Action Input"""
        # 检查是否是最终回答
        final_match = re.search(r"Final Answer:\s*(.+)", text, re.DOTALL)
        if final_match:
            return "FINAL", final_match.group(1).strip()

        # 解析 Action
        action_match = re.search(r"Action:\s*(\w+)", text)
        input_match = re.search(r"Action Input:\s*(.+?)(?:\n|$)", text, re.DOTALL)

        if action_match:
            action = action_match.group(1).strip()
            action_input = input_match.group(1).strip() if input_match else "{}"
            return action, action_input

        return None, None

    def _execute_tool(self, tool_name: str, tool_input: str) -> str:
        """执行工具调用"""
        if tool_name not in TOOLS:
            return f"错误：未知工具 '{tool_name}'"

        tool = TOOLS[tool_name]
        try:
            args = json.loads(tool_input) if tool_input and tool_input != "{}" else {}
            return tool["func"](**args)
        except json.JSONDecodeError:
            # 尝试解析简单字符串参数
            func = tool["func"]
            params = list(func.__code__.co_varnames[:func.__code__.co_argcount])
            if params:
                return func(tool_input.strip('"').strip("'"))
            return func()
        except Exception as e:
            return f"工具执行错误：{e}"

    def run(self, question: str) -> str:
        """运行 ReAct 推理循环"""
        print(f"\n{'='*60}")
        print(f"  问题: {question}")
        print(f"{'='*60}\n")

        messages = [
            {"role": "system", "content": self._build_system_prompt()},
            {"role": "user", "content": question},
        ]

        for step in range(1, self.max_steps + 1):
            # 调用 LLM
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0,
                stop=["Observation:"],  # 让 LLM 在 Observation 前停下
            )

            llm_output = response.choices[0].message.content.strip()

            # 解析动作
            action, action_input = self._parse_action(llm_output)

            if action == "FINAL":
                # 最终回答
                print(f"  💭 {llm_output}")
                print(f"\n{'='*60}")
                print(f"  ✅ 最终回答: {action_input}")
                print(f"{'='*60}\n")
                return action_input

            if action is None:
                # 无法解析，尝试让 LLM 继续
                print(f"  ⚠️ 无法解析 LLM 输出:\n  {llm_output}")
                messages.append({"role": "assistant", "content": llm_output})
                messages.append({
                    "role": "user",
                    "content": "请按照 Thought/Action/Action Input 或 Final Answer 的格式继续。",
                })
                continue

            # 显示思考和动作
            print(f"  Step {step}:")
            for line in llm_output.split("\n"):
                if line.strip():
                    print(f"    {line}")

            # 执行工具
            observation = self._execute_tool(action, action_input)
            print(f"    Observation: {observation}")
            print()

            # 将 LLM 输出和 Observation 加入消息
            messages.append({"role": "assistant", "content": llm_output})
            messages.append({
                "role": "user",
                "content": f"Observation: {observation}",
            })

        return "抱歉，我尝试了多个步骤但未能得出答案。"


# ============================================
# 运行演示
# ============================================

if __name__ == "__main__":
    print("\n" + "🧠 第7章：ReAct Agent 演示".center(56))
    print("观察 Agent 的 Thought → Action → Observation 循环\n")

    agent = ReActAgent()

    # 测试不同类型的问题
    questions = [
        "北京和上海哪个城市温度更高？高多少度？",
        "苹果公司和微软哪个市值更高？高出多少？",
        "现在几点了？如果距离下班还有2小时，下班时间是几点？",
    ]

    for q in questions:
        try:
            agent.run(q)
        except Exception as e:
            print(f"  ❌ 错误: {e}\n")
