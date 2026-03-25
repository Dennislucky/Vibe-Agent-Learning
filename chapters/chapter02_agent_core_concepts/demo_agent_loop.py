"""
第2章示例：模拟 Agent 的思考-行动-观察循环
无需 API Key，纯本地模拟 Agent 的决策过程
"""
import datetime
import math


# ============================================
# 定义工具
# ============================================

def tool_get_time() -> str:
    """获取当前时间"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def tool_calculate(expression: str) -> str:
    """安全的数学计算"""
    allowed = set("0123456789+-*/.() ")
    if not all(c in allowed for c in expression):
        return "错误：表达式包含不允许的字符"
    try:
        result = eval(expression, {"__builtins__": {}}, {"math": math})
        return str(result)
    except Exception as e:
        return f"计算错误：{e}"


def tool_search(query: str) -> str:
    """模拟搜索工具（返回预设数据）"""
    mock_data = {
        "北京天气": "北京今天晴，气温 18-26℃，空气质量良好",
        "python": "Python 是一种广泛使用的高级编程语言，最新版本为 3.12",
        "ai agent": "AI Agent 是能够自主感知、决策、行动的智能系统",
    }
    query_lower = query.lower()
    for key, value in mock_data.items():
        if key in query_lower:
            return value
    return f"未找到关于 '{query}' 的信息"


# ============================================
# 工具注册表
# ============================================

TOOLS = {
    "get_time": {
        "function": tool_get_time,
        "description": "获取当前时间",
        "params": [],
    },
    "calculate": {
        "function": tool_calculate,
        "description": "计算数学表达式",
        "params": ["expression"],
    },
    "search": {
        "function": tool_search,
        "description": "搜索信息",
        "params": ["query"],
    },
}


# ============================================
# 模拟 Agent 循环
# ============================================

def simulate_agent(user_input: str):
    """
    模拟 Agent 的决策过程
    （使用预设规则代替 LLM，帮助理解 Agent 的工作流程）
    """
    print(f"\n{'='*60}")
    print(f"  用户输入: {user_input}")
    print(f"{'='*60}\n")

    # Agent 的记忆
    memory = [{"role": "user", "content": user_input}]
    step = 0

    # 简单的规则来模拟 LLM 的决策（真实场景中由 LLM 完成）
    tasks = parse_tasks(user_input)

    for task in tasks:
        step += 1
        tool_name = task["tool"]
        tool_args = task["args"]

        # 思考阶段
        print(f"  🤔 Thought (步骤 {step}): {task['thought']}")

        # 行动阶段
        print(f"  🔧 Action: 调用工具 {tool_name}({tool_args})")
        tool = TOOLS[tool_name]
        if tool_args:
            result = tool["function"](tool_args)
        else:
            result = tool["function"]()

        # 观察阶段
        print(f"  👀 Observation: {result}")

        # 记录到记忆
        memory.append({
            "step": step,
            "thought": task["thought"],
            "action": f"{tool_name}({tool_args})",
            "observation": result,
        })
        print()

    # 最终回答
    final_answer = generate_answer(memory)
    print(f"  ✅ Final Answer: {final_answer}")
    print(f"\n{'='*60}\n")
    return final_answer


def parse_tasks(user_input: str) -> list:
    """根据用户输入解析任务（模拟 LLM 的规划能力）"""
    tasks = []
    input_lower = user_input.lower()

    if "时间" in input_lower or "几点" in input_lower:
        tasks.append({
            "thought": "用户想知道当前时间，我应该调用时间工具",
            "tool": "get_time",
            "args": "",
        })

    if "计算" in input_lower or "+" in input_lower or "-" in input_lower:
        # 提取数学表达式
        for expr in ["3.14 * 10 * 10", "100 + 200", "2 ** 10"]:
            if any(c in input_lower for c in expr.split()):
                tasks.append({
                    "thought": f"用户需要计算，我来调用计算工具",
                    "tool": "calculate",
                    "args": expr,
                })
                break
        else:
            tasks.append({
                "thought": "用户需要计算，我来调用计算工具",
                "tool": "calculate",
                "args": "100 + 200",
            })

    if "天气" in input_lower:
        tasks.append({
            "thought": "用户想查天气，我需要搜索天气信息",
            "tool": "search",
            "args": "北京天气",
        })

    if "搜索" in input_lower or "什么是" in input_lower:
        query = user_input.replace("搜索", "").replace("什么是", "").strip()
        tasks.append({
            "thought": f"用户想了解相关信息，我来搜索一下",
            "tool": "search",
            "args": query or "AI Agent",
        })

    if not tasks:
        tasks.append({
            "thought": "让我搜索一下相关信息",
            "tool": "search",
            "args": user_input,
        })

    return tasks


def generate_answer(memory: list) -> str:
    """根据记忆生成最终回答（模拟 LLM 生成回答）"""
    observations = [m["observation"] for m in memory if isinstance(m, dict) and "observation" in m]
    return "根据查询结果：" + "；".join(observations)


# ============================================
# 运行演示
# ============================================

if __name__ == "__main__":
    print("\n" + "🤖 Agent 决策循环演示".center(56))
    print("=" * 60)
    print("以下演示展示了 Agent 的 Thought-Action-Observation 循环\n")

    # 演示不同类型的用户请求
    simulate_agent("现在几点了？")
    simulate_agent("帮我查一下北京天气")
    simulate_agent("什么是 AI Agent？")
    simulate_agent("现在几点了？顺便查一下北京天气")  # 多步任务
