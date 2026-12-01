import os
from dotenv import load_dotenv

load_dotenv()  # Read the key from the .env file (.env is not uploaded to GitHub)

# Options: deepseek / openai / claude
LLM_PROVIDER = "deepseek"
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = "deepseek-v4-pro"  # or gpt-3.5-turbo, etc.