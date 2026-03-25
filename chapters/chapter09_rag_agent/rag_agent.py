"""
第9章 - RAG Agent 实现
构建一个基于知识库的问答 Agent
"""
import sys
import numpy as np

sys.path.insert(0, "../..")
from utils import get_openai_client, get_model_name


# ============================================
# 模拟知识库文档
# ============================================

KNOWLEDGE_BASE = """
# 公司产品 FAQ

## 退款政策
我们提供 30 天无理由退款政策。购买后 30 天内，如果您对产品不满意，可以申请全额退款。
退款申请流程：1) 登录账户 2) 进入"我的订单" 3) 点击"申请退款" 4) 填写退款原因 5) 提交等待审核。
退款一般在 3-5 个工作日内处理完成。

## 产品定价
我们提供三种套餐：
- 基础版：99 元/月，包含基本功能，适合个人用户
- 专业版：299 元/月，包含所有功能 + 优先技术支持，适合小团队
- 企业版：999 元/月，包含所有功能 + 专属客服 + API 访问 + 自定义部署，适合大企业
年付享 8 折优惠。

## 技术支持
技术支持渠道：
- 在线客服：工作日 9:00-18:00，网站右下角聊天入口
- 邮箱支持：support@example.com，24小时内回复
- 电话支持：400-123-4567（仅限专业版和企业版用户）
- 知识库文档：docs.example.com

## 账户安全
我们采用行业标准的安全措施保护您的账户：
- 所有数据传输使用 TLS 1.3 加密
- 密码使用 bcrypt 哈希加密存储
- 支持双因素认证（2FA）
- 每次登录都有异常检测
- 数据每日自动备份到异地数据中心

## 功能更新
我们每两周发布一次产品更新。最近更新包括：
- v2.5：新增 AI 智能分析功能，自动生成数据报告
- v2.4：优化了文件上传速度，支持批量上传
- v2.3：新增团队协作功能，支持多人实时编辑

## API 使用
API 文档地址：api.example.com/docs
API 密钥获取：登录后在"设置-API密钥"中生成。
请求限制：基础版 100 次/分钟，专业版 1000 次/分钟，企业版不限制。
API 支持 RESTful 和 GraphQL 两种接口。
"""


# ============================================
# 文档切分
# ============================================

def split_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list[str]:
    """
    按段落切分文本

    优先按段落切分（更自然），如果段落太长再按字数切分
    """
    # 按双换行分段
    paragraphs = text.strip().split("\n\n")

    chunks = []
    current_chunk = ""

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        if len(current_chunk) + len(para) < chunk_size:
            current_chunk += "\n\n" + para if current_chunk else para
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = para

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


# ============================================
# 向量存储
# ============================================

class SimpleVectorStore:
    """简单的向量存储（基于 NumPy 的余弦相似度搜索）"""

    def __init__(self, client, embedding_model: str = "text-embedding-3-small"):
        self.client = client
        self.embedding_model = embedding_model
        self.chunks = []
        self.embeddings = []

    def add_texts(self, texts: list[str]):
        """添加文本到向量存储"""
        for text in texts:
            embedding = self._get_embedding(text)
            self.chunks.append(text)
            self.embeddings.append(embedding)

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        """搜索最相关的文本块"""
        if not self.embeddings:
            return []

        query_embedding = np.array(self._get_embedding(query))

        # 计算余弦相似度
        similarities = []
        for emb in self.embeddings:
            emb = np.array(emb)
            sim = np.dot(query_embedding, emb) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(emb)
            )
            similarities.append(sim)

        # 获取 top_k 个最相似的
        top_indices = np.argsort(similarities)[-top_k:][::-1]

        results = []
        for idx in top_indices:
            results.append({
                "text": self.chunks[idx],
                "score": float(similarities[idx]),
            })

        return results

    def _get_embedding(self, text: str) -> list[float]:
        """获取文本嵌入向量"""
        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=text,
        )
        return response.data[0].embedding


# ============================================
# RAG Agent
# ============================================

class RAGAgent:
    """基于 RAG 的知识库问答 Agent"""

    def __init__(self):
        self.client = get_openai_client()
        self.model = get_model_name()
        self.store = SimpleVectorStore(self.client)
        self.conversation_history = []

    def load_knowledge(self, text: str):
        """加载知识库"""
        chunks = split_text(text)
        print(f"  📥 切分为 {len(chunks)} 个文档块")

        self.store.add_texts(chunks)
        print(f"  ✅ 知识库加载完成（共 {len(self.store.chunks)} 个块）")

    def ask(self, question: str) -> str:
        """基于知识库回答问题"""
        # 1. 检索相关文档
        results = self.store.search(question, top_k=3)

        context_parts = []
        for i, r in enumerate(results, 1):
            print(f"  🔍 检索到文档块 {i} (相似度: {r['score']:.3f})")
            context_parts.append(r["text"])

        context = "\n\n---\n\n".join(context_parts)

        # 2. 构建 RAG Prompt
        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个公司的智能客服助手。请严格根据提供的参考文档来回答用户问题。\n"
                    "规则：\n"
                    "1. 只基于参考文档中的信息回答\n"
                    "2. 如果文档中没有相关信息，请明确说'抱歉，文档中未找到相关信息'\n"
                    "3. 回答要清晰、有条理\n"
                    "4. 不要编造不在文档中的信息"
                ),
            },
            {
                "role": "user",
                "content": f"参考文档：\n{context}\n\n用户问题：{question}",
            },
        ]

        # 3. 调用 LLM 生成回答
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0,
        )

        answer = response.choices[0].message.content
        return answer


# ============================================
# 运行演示
# ============================================

def main():
    print("\n" + "=" * 50)
    print("  📚 RAG Agent - 公司知识库助手")
    print("=" * 50)
    print()

    agent = RAGAgent()

    # 加载知识库
    print("  正在加载知识库...")
    agent.load_knowledge(KNOWLEDGE_BASE)
    print()

    # 测试问题
    questions = [
        "退款政策是什么？怎么申请退款？",
        "你们有哪些套餐？价格分别是多少？",
        "如何联系技术支持？",
        "API 的请求限制是多少？",
        "你们的数据安全措施有哪些？",
    ]

    for q in questions:
        print(f"\n  {'─'*46}")
        print(f"  👤 问: {q}")
        answer = agent.ask(q)
        print(f"  🤖 答: {answer}")

    # 交互模式
    print(f"\n\n{'='*50}")
    print("  现在你可以自己提问了（输入 quit 退出）")
    print(f"{'='*50}\n")

    while True:
        try:
            user_input = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not user_input or user_input.lower() == "quit":
            break

        answer = agent.ask(user_input)
        print(f"🤖: {answer}\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n  ❌ 错误: {e}")
        print("  请确保 .env 文件中已配置正确的 API Key。")
