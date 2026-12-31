import os

# 配置：供应商可替换，换模型只改这里
# 默认走本地 Magpie 网关（OpenAI 兼容接口）
BASE_URL = os.environ.get("LLM_BASE_URL", "https://your-gateway.example.com/v1")
API_KEY = os.environ.get("LLM_API_KEY", "")  # 从环境变量读取，不要把真实密钥写进代码
CHAT_MODEL = "auto/deepseek-flash"   # 生成答案用，可换
EMBED_MODEL = "local-embedding/bge-m3"  # 网关本地向量化，1024维
MANUAL_PDF = "data/v20_operating_instructions_2017_zh.pdf"
CHUNK_SIZE = 500            # 每块约500字
CHUNK_OVERLAP = 50          # 块之间重叠50字，防止答案被切断
TOP_K = 3                   # 检索返回最像的3块
