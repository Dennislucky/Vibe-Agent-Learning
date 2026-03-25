"""
第8章 - 多 Agent 协作系统
实现一个 "研究员 + 写手 + 审稿人" 的博客写作流水线
"""
import sys

sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name


# ============================================
# 基础 Agent 类
# ============================================

class Agent:
    """单个角色 Agent"""

    def __init__(self, name: str, role_prompt: str):
        self.name = name
        self.role_prompt = role_prompt
        self.client = get_openai_client()
        self.model = get_model_name()

    def run(self, task: str) -> str:
        """执行任务"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.role_prompt},
                {"role": "user", "content": task},
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content


# ============================================
# 多 Agent 写作系统
# ============================================

class BlogWritingTeam:
    """博客写作团队：研究员 + 写手 + 审稿人"""

    def __init__(self):
        # 研究员 Agent
        self.researcher = Agent(
            name="🔍 研究员",
            role_prompt=(
                "你是一个技术研究员。你的任务是搜集和整理关于指定主题的关键信息。\n"
                "请输出：\n"
                "1. 主题概述（2-3句话）\n"
                "2. 3-5 个关键知识点（每个 1-2 句话）\n"
                "3. 最新趋势或发展（2-3 点）\n"
                "保持信息准确、简洁。"
            ),
        )

        # 写手 Agent
        self.writer = Agent(
            name="✍️  写手",
            role_prompt=(
                "你是一个技术博客写手。你的任务是根据提供的研究资料撰写一篇通俗易懂的技术博客。\n"
                "要求：\n"
                "1. 标题吸引人\n"
                "2. 有引言、正文（分小节）、总结\n"
                "3. 语言通俗易懂，面向初学者\n"
                "4. 400-600 字\n"
                "5. 适当使用比喻和例子"
            ),
        )

        # 审稿人 Agent
        self.reviewer = Agent(
            name="📋 审稿人",
            role_prompt=(
                "你是一个严格的技术文章审稿人。你的任务是审核文章并给出修改建议。\n"
                "请输出：\n"
                "1. 总体评分（1-10 分）\n"
                "2. 优点（2-3 个）\n"
                "3. 需要改进的地方（2-3 个，要具体）\n"
                "4. 修改建议\n"
                "要客观、专业、有建设性。"
            ),
        )

    def run(self, topic: str) -> dict:
        """运行多 Agent 写作流水线"""
        print(f"\n{'='*60}")
        print(f"  📝 多 Agent 博客写作系统")
        print(f"  主题: {topic}")
        print(f"{'='*60}\n")

        # 阶段1: 研究
        print(f"  {self.researcher.name} 正在搜集资料...")
        research = self.researcher.run(
            f"请搜集和整理关于「{topic}」的关键信息和最新发展。"
        )
        print(f"  ✅ 研究完成\n")

        # 阶段2: 写作
        print(f"  {self.writer.name} 正在撰写文章...")
        draft = self.writer.run(
            f"请根据以下研究资料，写一篇关于「{topic}」的技术博客：\n\n{research}"
        )
        print(f"  ✅ 文章初稿完成\n")

        # 阶段3: 审核
        print(f"  {self.reviewer.name} 正在审核文章...")
        review = self.reviewer.run(
            f"请审核以下关于「{topic}」的技术博客：\n\n{draft}"
        )
        print(f"  ✅ 审核完成\n")

        # 输出结果
        result = {
            "topic": topic,
            "research": research,
            "draft": draft,
            "review": review,
        }

        self._print_result(result)
        return result

    def _print_result(self, result: dict):
        """打印最终结果"""
        print(f"{'='*60}")
        print(f"  📄 最终输出")
        print(f"{'='*60}")

        print(f"\n{'─'*40}")
        print(f"  🔍 研究资料")
        print(f"{'─'*40}")
        print(result["research"])

        print(f"\n{'─'*40}")
        print(f"  ✍️  文章")
        print(f"{'─'*40}")
        print(result["draft"])

        print(f"\n{'─'*40}")
        print(f"  📋 审核意见")
        print(f"{'─'*40}")
        print(result["review"])
        print()


# ============================================
# 监督者模式（附加演示）
# ============================================

class SupervisorSystem:
    """监督者模式：由一个 Agent 动态分配任务"""

    def __init__(self):
        self.client = get_openai_client()
        self.model = get_model_name()

        self.agents = {
            "researcher": Agent("🔍 研究员", "你是研究员，负责搜集整理信息。"),
            "writer": Agent("✍️ 写手", "你是写手，负责撰写文章。"),
            "analyst": Agent("📊 分析师", "你是数据分析师，负责分析和解读数据。"),
        }

    def run(self, task: str) -> str:
        """监督者分析任务并分配"""
        # 1. 监督者决定分配给谁
        decision_response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "你是一个团队监督者。根据任务内容，决定分配给哪个团队成员。\n"
                        f"可用成员：{list(self.agents.keys())}\n"
                        "只回复成员名称，不要其他内容。"
                    ),
                },
                {"role": "user", "content": task},
            ],
            temperature=0,
        )

        assigned = decision_response.choices[0].message.content.strip().lower()

        # 2. 找到对应 Agent
        agent = None
        for name in self.agents:
            if name in assigned:
                agent = self.agents[name]
                break

        if agent is None:
            agent = list(self.agents.values())[0]

        print(f"  👑 监督者决定: 将任务分配给 {agent.name}")

        # 3. 执行任务
        result = agent.run(task)
        return result


# ============================================
# 运行
# ============================================

if __name__ == "__main__":
    print("\n" + "🤝 第8章：多 Agent 协作系统".center(56))

    # 运行博客写作流水线
    team = BlogWritingTeam()

    try:
        team.run("AI Agent 的核心概念与未来发展")
    except Exception as e:
        print(f"  ❌ 错误: {e}")
        print("  请检查 .env 文件中的 API Key 配置。\n")
