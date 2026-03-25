"""
第5章示例：Agent 记忆系统演示
包含短期记忆（对话历史）和事实记忆的完整实现
无需 API Key 即可运行基础演示
"""


# ============================================
# 短期记忆：滑动窗口
# ============================================

class SlidingWindowMemory:
    """滑动窗口记忆：只保留最近 N 轮对话"""

    def __init__(self, system_prompt: str, max_turns: int = 5):
        self.system_prompt = {"role": "system", "content": system_prompt}
        self.history = []
        self.max_turns = max_turns

    def add_user(self, content: str):
        self.history.append({"role": "user", "content": content})
        self._trim()

    def add_assistant(self, content: str):
        self.history.append({"role": "assistant", "content": content})
        self._trim()

    def _trim(self):
        max_messages = self.max_turns * 2
        if len(self.history) > max_messages:
            self.history = self.history[-max_messages:]

    def get_messages(self) -> list:
        return [self.system_prompt] + self.history

    def __str__(self):
        lines = [f"[System] {self.system_prompt['content']}"]
        for msg in self.history:
            role = "User" if msg["role"] == "user" else "Assistant"
            lines.append(f"[{role}] {msg['content']}")
        return "\n".join(lines)


# ============================================
# 工作记忆：任务状态
# ============================================

class WorkingMemory:
    """工作记忆：跟踪任务执行状态"""

    def __init__(self):
        self.current_task = None
        self.plan = []
        self.completed_steps = []
        self.results = {}

    def set_task(self, task: str, plan: list[str]):
        self.current_task = task
        self.plan = plan
        self.completed_steps = []
        self.results = {}

    def complete_step(self, step: str, result: str):
        self.completed_steps.append(step)
        self.results[step] = result

    @property
    def is_complete(self) -> bool:
        return len(self.completed_steps) >= len(self.plan)

    def get_status(self) -> str:
        total = len(self.plan)
        done = len(self.completed_steps)
        lines = [
            f"📋 任务: {self.current_task}",
            f"📊 进度: {done}/{total}",
        ]
        for i, step in enumerate(self.plan, 1):
            status = "✅" if step in self.completed_steps else "⬜"
            result = f" → {self.results[step]}" if step in self.results else ""
            lines.append(f"   {status} {i}. {step}{result}")
        return "\n".join(lines)


# ============================================
# 事实记忆：Key-Value 存储
# ============================================

class FactMemory:
    """事实记忆：记住关键信息"""

    def __init__(self):
        self.facts = {}

    def remember(self, key: str, value: str):
        self.facts[key] = value
        print(f"  💾 记住: {key} = {value}")

    def recall(self, key: str) -> str:
        value = self.facts.get(key)
        if value:
            print(f"  🔍 回忆: {key} = {value}")
        else:
            print(f"  ❓ 不记得: {key}")
        return value

    def get_all(self) -> dict:
        return self.facts.copy()

    def __str__(self):
        if not self.facts:
            return "（暂无记忆）"
        return "\n".join(f"  • {k}: {v}" for k, v in self.facts.items())


# ============================================
# 综合记忆系统
# ============================================

class AgentMemory:
    """Agent 完整记忆系统"""

    def __init__(self, system_prompt: str = "你是一个有用的助手。"):
        self.conversation = SlidingWindowMemory(system_prompt)
        self.working = WorkingMemory()
        self.facts = FactMemory()

    def get_context_summary(self) -> str:
        """生成上下文摘要"""
        parts = []
        if self.facts.facts:
            parts.append(f"已知信息：\n{self.facts}")
        if self.working.current_task:
            parts.append(f"\n{self.working.get_status()}")
        return "\n".join(parts) if parts else "（无额外上下文）"


# ============================================
# 演示
# ============================================

def demo_sliding_window():
    """演示1：滑动窗口记忆"""
    print("\n" + "=" * 50)
    print("  演示1：滑动窗口记忆（max_turns=3）")
    print("=" * 50)

    mem = SlidingWindowMemory("你是一个助手。", max_turns=3)

    conversations = [
        ("你好", "你好！有什么可以帮你的？"),
        ("我叫小明", "你好，小明！"),
        ("我喜欢Python", "Python是个好语言！"),
        ("1+1等于几", "1+1=2"),
        ("我叫什么", "..."),  # 如果窗口太小，可能已经忘了
    ]

    for user_msg, assistant_msg in conversations:
        mem.add_user(user_msg)
        mem.add_assistant(assistant_msg)
        print(f"\n  添加对话后，当前记忆中有 {len(mem.history)} 条消息")

    print(f"\n  最终记忆内容（只保留最近3轮）：")
    for msg in mem.history:
        role = "👤" if msg["role"] == "user" else "🤖"
        print(f"  {role} {msg['content']}")


def demo_working_memory():
    """演示2：工作记忆"""
    print("\n" + "=" * 50)
    print("  演示2：工作记忆（任务跟踪）")
    print("=" * 50)

    wm = WorkingMemory()

    # 设置任务
    wm.set_task(
        "分析销售数据并发送报告",
        ["读取CSV文件", "数据分析", "生成图表", "写报告", "发送邮件"]
    )

    print(f"\n{wm.get_status()}")

    # 模拟执行
    steps_results = [
        ("读取CSV文件", "成功读取 1000 行数据"),
        ("数据分析", "月均销售额 50 万，环比增长 15%"),
        ("生成图表", "已生成柱状图和趋势图"),
    ]

    for step, result in steps_results:
        print(f"\n  ▶ 执行: {step}")
        wm.complete_step(step, result)
        print(f"{wm.get_status()}")


def demo_fact_memory():
    """演示3：事实记忆"""
    print("\n" + "=" * 50)
    print("  演示3：事实记忆（Key-Value）")
    print("=" * 50)

    fm = FactMemory()

    print("\n  记住一些信息：")
    fm.remember("用户名", "小明")
    fm.remember("偏好语言", "Python")
    fm.remember("项目", "AI Agent 教程")

    print("\n  尝试回忆：")
    fm.recall("用户名")
    fm.recall("偏好语言")
    fm.recall("生日")  # 不存在的信息

    print(f"\n  所有记忆：\n{fm}")


def demo_full_memory_system():
    """演示4：完整记忆系统"""
    print("\n" + "=" * 50)
    print("  演示4：完整记忆系统")
    print("=" * 50)

    agent_mem = AgentMemory("你是一个智能助手。")

    # 记住用户信息
    agent_mem.facts.remember("用户名", "小明")
    agent_mem.facts.remember("角色", "初学者")

    # 设置任务
    agent_mem.working.set_task(
        "学习 AI Agent",
        ["理解概念", "学习LLM基础", "掌握工具使用", "动手实践"]
    )

    # 添加对话
    agent_mem.conversation.add_user("我想学习 AI Agent")
    agent_mem.conversation.add_assistant("好的！让我们从基础概念开始。")

    # 完成第一步
    agent_mem.working.complete_step("理解概念", "已理解 Agent 的定义和核心组件")

    # 显示完整上下文
    print(f"\n  📌 Agent 上下文摘要：")
    print(f"  {'-'*40}")
    print(f"  {agent_mem.get_context_summary()}")


if __name__ == "__main__":
    print("\n" + "💾 第5章：记忆系统演示".center(46))

    demo_sliding_window()
    demo_working_memory()
    demo_fact_memory()
    demo_full_memory_system()
