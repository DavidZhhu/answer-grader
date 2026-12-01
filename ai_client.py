from openai import OpenAI
from config import LLM_PROVIDER, LLM_API_KEY, LLM_MODEL
import time
import csv


def _load_genders(path: str = "roster.csv") -> tuple:
    """Read student genders from roster.csv (Name,Pronoun); this file contains student names and is not uploaded to GitHub"""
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
                print(f"  [Warning] API call failed (attempt {attempt}/{max_retries}): {e}")
                if attempt < max_retries:
                    time.sleep(2 * attempt)
        return "[Feedback generation failed]"
    else:
        raise ValueError(f"Unsupported provider: {LLM_PROVIDER}")

def generate_feedback(name: str, correct_nums: list, wrong_nums: list, correct_topics: list, wrong_topics: list) -> str:
    """Generate personalized feedback. correct_nums/wrong_nums are lists of question numbers; correct_topics/wrong_topics are lists of topics"""
    correct_nums_str = ", ".join(map(str, correct_nums)) if correct_nums else "None"
    wrong_nums_str = ", ".join(map(str, wrong_nums)) if wrong_nums else "None"
    correct_str = ", ".join(correct_topics) if correct_topics else "None"
    wrong_str = ", ".join(wrong_topics) if wrong_topics else "None"

    girls, boys = _load_genders()
    prompt = (
        f"You are a warm morning-test assistant (do not write the feedback in a teacher's voice). Today, student {name}:\n"
        f"[Question numbers answered correctly] {correct_nums_str}\n"
        f"[Question numbers answered incorrectly] {wrong_nums_str}\n"
        f"[Topics mastered well] {correct_str}\n"
        f"[Topics that need work] {wrong_str}\n\n"
        "Please write a personalized comment with the following requirements:\n"
        "1. First acknowledge what the student did well. Group the specific topics in [Topics mastered well] above into higher-level categories (e.g. 'algebraic operations and simplification', 'geometry and analytic geometry', 'trigonometric functions', 'sequences and series', 'exponents and logarithms'), and describe the student's areas of strength in general terms; do not list the original topic names one by one;\n"
        "2. Then point out what needs work. Likewise, group [Topics that need work] into broad categories, tactfully point out the weak areas in general terms, and give brief suggestions;\n"
        "3. End with one sentence of encouragement;\n"
        "4. At least 50 and at most 120 characters in total;\n"
        "5. If the student got everything right, just give strong praise in warm language; the length is flexible;\n"
        "6. If the student got everything wrong, give a full analysis of the weak areas and special encouragement; the length is flexible;\n"
        "7. Do not use line breaks; write everything on one line\n"
        "8. Stay objective and keep subjective judgements to a minimum.\n"
        "9. Avoid internet slang; keep the language formal and professional.\n"
        "10. Do not mention question numbers; describe things using the grouped topic categories.\n"
        "11. The feedback is written for parents, so do not use 'you'; instead describe how the student did today.\n"
        "12. Do not mention scores, how many questions were right or wrong, or phrases such as 'question X was right' or 'question Y was wrong'.\n"
        "13. Address the student by their given name: e.g. 李贞瑶 is addressed as 贞瑶同学, but if the name has only two characters, e.g. 严烁, address them as 严烁同学.\n"
        "14. Return only the comment itself, with no prefix.\n"
        "15. If only one question is wrong, still give lots of encouragement and praise.\n"
        f"16. {', '.join(girls)} are girls, use 她 (she); {', '.join(boys)} are boys, use 他 (he).\n"
        "17. The grouped categories must cover the original topics provided above, and must not introduce areas completely unrelated to them.\n"
        "18. The content must not contain any line breaks and must be written in Chinese only."
        "19. The feedback must begin with the morning-test score in the form score/total, e.g. 17/20 (very important!!)"
    )
    messages = [{"role": "user", "content": prompt}]
    return _call_llm(messages).strip()