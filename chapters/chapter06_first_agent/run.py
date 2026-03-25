"""
第6章 - 运行 Agent 的入口
使用方法: python run.py
"""
from agent import SimpleAgent


def main():
    print()
    print("=" * 50)
    print("  🤖 个人助手 Agent")
    print("  " + "-" * 46)
    print("  功能: 查天气 | 计算 | 搜索知识 | 查时间")
    print("  命令: quit=退出  reset=重置对话  memory=查看记忆")
    print("=" * 50)
    print()

    agent = SimpleAgent()

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！👋")
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("再见！👋")
            break

        if user_input.lower() == "reset":
            agent.reset()
            continue

        if user_input.lower() == "memory":
            agent.show_memory()
            continue

        # 调用 Agent
        try:
            response = agent.chat(user_input)
            print(f"🤖: {response}")
            print()
        except Exception as e:
            print(f"❌ 错误: {e}")
            print("  请检查 .env 文件中的 API Key 配置是否正确。\n")


if __name__ == "__main__":
    main()
