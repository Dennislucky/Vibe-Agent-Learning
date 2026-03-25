"""
第1章示例：对比普通 LLM 调用与 Agent 的区别
"""
import datetime
import sys
sys.path.insert(0, "../..")
from utils import chat_with_llm


# ============================================
# 示例1：普通 LLM 调用 — 只能"说"，不能"做"
# ============================================

def simple_llm_call():
    """普通 LLM 调用：只能回答问题，不能执行操作"""
    response = chat_with_llm([
        {"role": "user", "content": "现在几点了？"}
    ])
    print("【普通 LLM 回答】")
    print(response)
    print()
    # LLM 会说 "我无法获取当前时间" 之类的回答


# ============================================
# 示例2：Agent 式调用 — 能"说"也能"做"
# ============================================

def get_current_time() -> str:
    """工具函数：获取当前时间"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def simple_agent():
    """简单 Agent 概念演示：能够使用工具来获取真实信息"""
    user_request = "现在几点了？"

    print("【Agent 思考过程】")
    print(f"  1. 收到用户问题：{user_request}")
    print(f"  2. 分析：我需要获取当前时间 → 调用 get_current_time() 工具")

    # Agent 使用工具
    current_time = get_current_time()
    print(f"  3. 工具返回结果：{current_time}")

    # Agent 组织回答
    answer = f"现在的时间是 {current_time}"
    print(f"  4. 生成最终回答：{answer}")
    print()
    return answer


if __name__ == "__main__":
    print("=" * 50)
    print("  对比：普通 LLM  vs  Agent")
    print("=" * 50)
    print()

    # 运行 Agent 演示（无需 API Key）
    simple_agent()

    # 运行 LLM 演示（需要配置 API Key）
    # simple_llm_call()
