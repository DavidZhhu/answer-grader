import os
from dotenv import load_dotenv

load_dotenv()  # 从 .env 文件读取密钥（.env 不上传到 GitHub）

# 可选 deepseek / openai / claude
LLM_PROVIDER = "deepseek"
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = "deepseek-v4-pro"  # 或 gpt-3.5-turbo 等