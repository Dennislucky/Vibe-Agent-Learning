"""
第3章示例代码：LLM 基础调用
运行前请确保已配置 .env 文件中的 API Key
"""
import sys
import json

sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name


def demo_basic_call():
    """示例1：最基本的 LLM 调用"""
    print("=" * 50)
    print("示例1：基本 LLM 调用")
    print("=" * 50)

    client = get_openai_client()
    model = get_model_name()

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": "用一句话解释什么是 AI Agent"}
        ],
    )

    print(f"回答：{response.choices[0].message.content}")
    print(f"使用 Tokens：{response.usage.total_tokens}")
    print()


def demo_temperature():
    """示例2：Temperature 参数对比"""
    print("=" * 50)
    print("示例2：Temperature 参数对比")
    print("=" * 50)

    client = get_openai_client()
    model = get_model_name()

    prompt = "写一个形容'快乐'的比喻句"

    for temp in [0.0, 0.7, 1.0]:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temp,
        )
        print(f"  Temperature={temp}: {response.choices[0].message.content}")

    print()


def demo_system_prompt():
    """示例3：不同 System Prompt 的效果"""
    print("=" * 50)
    print("示例3：System Prompt 角色对比")
    print("=" * 50)

    client = get_openai_client()
    model = get_model_name()

    personas = [
        ("程序员", "你是一个资深Python程序员，回答简洁专业。"),
        ("小学老师", "你是一个耐心的小学老师，用最简单的语言和比喻来解释。"),
        ("诗人", "你是一个浪漫的诗人，用诗意的语言来回答一切问题。"),
    ]

    question = "什么是递归？"

    for name, system_prompt in personas:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
            temperature=0.7,
        )
        print(f"\n  【{name}】的回答：")
        print(f"  {response.choices[0].message.content[:150]}...")

    print()


def demo_structured_output():
    """示例4：结构化 JSON 输出"""
    print("=" * 50)
    print("示例4：结构化 JSON 输出")
    print("=" * 50)

    client = get_openai_client()
    model = get_model_name()

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "你是一个任务分析助手。将用户请求分解为步骤。"
                    '以 JSON 格式输出，格式：{"task": "任务名", "steps": [{"step": 1, "action": "描述"}]}'
                ),
            },
            {
                "role": "user",
                "content": "帮我分析这个月的销售数据并发送报告给老板",
            },
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    result = json.loads(response.choices[0].message.content)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print()


def demo_multi_turn():
    """示例5：多轮对话"""
    print("=" * 50)
    print("示例5：多轮对话（对话历史管理）")
    print("=" * 50)

    client = get_openai_client()
    model = get_model_name()

    messages = [
        {"role": "system", "content": "你是一个Python编程助手，回答简洁。"},
    ]

    questions = [
        "什么是列表推导式？",
        "给我一个例子",         # 上下文相关
        "如何加入条件过滤？",    # 继续追问
    ]

    for q in questions:
        messages.append({"role": "user", "content": q})

        response = client.chat.completions.create(
            model=model,
            messages=messages,
        )
        answer = response.choices[0].message.content
        messages.append({"role": "assistant", "content": answer})

        print(f"\n  用户：{q}")
        print(f"  助手：{answer[:200]}")

    print()


if __name__ == "__main__":
    print("\n🧠 第3章：LLM 基础调用演示\n")

    demo_basic_call()
    demo_temperature()
    demo_system_prompt()
    demo_structured_output()
    demo_multi_turn()
