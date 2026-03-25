"""
第10章 - 智能研究助手：主应用入口
综合实战项目 — 集成 Tool Use + RAG + Memory 的完整 Agent

使用方法: python app.py
"""
from research_agent import ResearchAgent


def print_banner():
    """打印启动横幅"""
    print()
    print("╭" + "─" * 48 + "╮")
    print("│" + "🎓 智能研究助手 v1.0".center(42) + "│")
    print("│" + "│")
    print("│" + "  功能: 搜索 | 写作 | 计算 | 知识问答 | 天气  " + "│")
    print("│" + "  命令: quit=退出  reset=重置  help=帮助       " + "│")
    print("╰" + "─" * 48 + "╯")
    print()


def print_help():
    """打印帮助信息"""
    print("""
  📖 使用说明：
  ─────────────────────────────────────
  直接输入问题即可，例如：
  • "搜索一下 AI Agent 的最新发展"
  • "帮我计算 (100 + 200) * 3"
  • "什么是 ReAct 模式？"（查知识库）
  • "帮我写一段关于 AI 的总结"
  • "北京天气怎么样？"
  • "现在几点了？"

  特殊命令：
  • quit  — 退出程序
  • reset — 重置对话历史
  • help  — 显示此帮助
  """)


def main():
    print_banner()

    # 初始化 Agent
    try:
        agent = ResearchAgent()
        agent.initialize()
    except Exception as e:
        print(f"  ❌ 初始化失败: {e}")
        print("  请确保 .env 文件配置正确。")
        print("  参考 .env.example 文件进行配置。\n")
        return

    print("  💡 输入 help 查看使用说明\n")

    # 主循环
    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n  再见！👋\n")
            break

        if not user_input:
            continue

        cmd = user_input.lower()

        if cmd == "quit":
            print("\n  再见！👋\n")
            break

        if cmd == "reset":
            agent.reset()
            print("  💭 对话已重置\n")
            continue

        if cmd == "help":
            print_help()
            continue

        # 调用 Agent
        try:
            response = agent.chat(user_input)
            print(f"\n🤖: {response}\n")
        except Exception as e:
            print(f"\n  ❌ 错误: {e}")
            print("  请检查网络连接和 API Key 配置。\n")


if __name__ == "__main__":
    main()
