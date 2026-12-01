from openai import OpenAI
from config import LLM_PROVIDER, LLM_API_KEY, LLM_MODEL
import time
import csv


def _load_genders(path: str = "roster.csv") -> tuple:
    """从 roster.csv（Name,Pronoun）读取学生性别；该文件含学生姓名，不上传到 GitHub"""
    girls, boys = [], []
    try:
        with open(path, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                (girls if row["Pronoun"].strip() == "she" else boys).append(row["Name"].strip())
    except FileNotFoundError:
        pass
    return girls, boys

def _call_llm(messages: list, max_retries: int = 3) -> str:
    if LLM_PROVIDER in ("openai", "deepseek"):
        if LLM_PROVIDER == "deepseek":
            client = OpenAI(
                api_key=LLM_API_KEY,
                base_url="https://api.deepseek.com/v1",
                timeout=30.0
            )
        else:
            client = OpenAI(api_key=LLM_API_KEY, timeout=30.0)

        for attempt in range(1, max_retries + 1):
            try:
                response = client.chat.completions.create(
                    model=LLM_MODEL,
                    messages=messages,
                    temperature=0.7
                )
                return response.choices[0].message.content
            except Exception as e:
                print(f"  [警告] API 调用失败（第 {attempt}/{max_retries} 次）: {e}")
                if attempt < max_retries:
                    time.sleep(2 * attempt)
        return "[反馈生成失败]"
    else:
        raise ValueError(f"Unsupported provider: {LLM_PROVIDER}")

def generate_feedback(name: str, correct_nums: list, wrong_nums: list, correct_topics: list, wrong_topics: list) -> str:
    """生成个性化反馈，correct_nums/wrong_nums 为题号列表，correct_topics/wrong_topics 为知识点列表"""
    correct_nums_str = "、".join(map(str, correct_nums)) if correct_nums else "无"
    wrong_nums_str = "、".join(map(str, wrong_nums)) if wrong_nums else "无"
    correct_str = "、".join(correct_topics) if correct_topics else "无"
    wrong_str = "、".join(wrong_topics) if wrong_topics else "无"

    girls, boys = _load_genders()
    prompt = (
        f"你是一位温暖的晨测助手（不要以老师的口吻来写反馈）。学生{name}今天：\n"
        f"【做对的题目序号】{correct_nums_str}\n"
        f"【做错的题目序号】{wrong_nums_str}\n"
        f"【掌握较好的知识点】{correct_str}\n"
        f"【需要加强的知识点】{wrong_str}\n\n"
        "请写一段个性化评语，要求：\n"
        "1. 先肯定学生做得好的方面。你需要将上面【掌握较好的知识点】中的具体知识点归纳为更高层级的大类（如'代数运算与化简'、'几何与解析几何'、'三角函数'、'数列与级数'、'指数与对数'等），用概括性的语言描述学生的优势领域，不要逐个罗列原始知识点名称；\n"
        "2. 再指出需要加强的方面。同样将【需要加强的知识点】归纳为大类，用概括性语言委婉提示薄弱环节，并给出简要建议；\n"
        "3. 最后给一句鼓励语；\n"
        "4. 总字数至少50字，最多120字；\n"
        "5. 如果学生全部做对，只需用温暖的语言大力表扬，灵活字数；\n"
        "6. 如果学生全部做错，需要全面分析薄弱点并给予特别鼓励，灵活字数；\n"
        "7. 避免出现换行符，所有内容都写在一行\n"
        "8. 保持客观，减少主观评价。\n"
        "9. 避免使用网络用语和 slang，保持语言的正式和专业。\n"
        "10. 避免提及题目序号，用归纳后的知识大类来表述。\n"
        "11. 反馈是写给家长的，所以内容避免出现'你'，而是某同学今天怎么怎么样。\n"
        "12. 避免提及分数，对了几题以及错了多少题，以及第几题对了，第几题错了这类的话术。\n"
        "13. 称呼学生以他/她的名字，如李贞瑶就称呼为贞瑶同学，但如果名字只有两个字，如严烁，那就称呼为严烁同学。\n"
        "14. 只返回评语本身，不要加前缀。\n"
        "15. 如果只错了一题，也需要大大的鼓励和夸奖。\n"
        f"16. {'，'.join(girls)}为女生，用她；{'，'.join(boys)}为男生，用他。\n"
        "17. 归纳的大类必须能涵盖上面提供的原始知识点，不可引入与原始知识点完全无关的领域。\n"
        "18. 内容不能带有任何换行符，只能使用中文。"
        "19. 反馈最开始需要带上晨测分数，形式为分数/总分，如17/20（非常重要！！）"
    )
    messages = [{"role": "user", "content": prompt}]
    return _call_llm(messages).strip()