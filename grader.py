import csv
import re
from typing import List
from dataclasses import dataclass
from ai_client import generate_feedback

@dataclass
class QuestionStats:
    question_num: int
    accuracy: float
    correct_count: int
    wrong_count: int

    def to_row(self) -> dict:
        return {
            '题号': self.question_num,
            '正确率': f"{self.accuracy:.1f}%",
            '正确人数': self.correct_count,
            '错误人数': self.wrong_count
        }

class Answer:
    def __init__(self, name: str, choices: List[str]):
        self.name = name
        self.choices = [c.strip().upper() if c.strip() else '' for c in choices]
        self.total = len(choices)

    def compare_with(self, standard: 'Answer') -> dict:
        correct_nums = []
        wrong_nums = []
        for i, (s_choice, my_choice) in enumerate(
            zip(standard.choices, self.choices), start=1
        ):
            if my_choice == s_choice:
                correct_nums.append(i)
            else:
                wrong_nums.append(i)
        return {
            'correct_count': len(correct_nums),
            'correct_nums': correct_nums,
            'wrong_nums': wrong_nums
        }

class Grader:
    def __init__(self, answer_file: str, student_file: str):
        self.standard_answer = self._load_answer(answer_file)
        self.student_answers = self._load_students(student_file)

    def _load_answer(self, path: str) -> Answer:
        with open(path, encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if not row:
                    continue
                if row[0].strip() == '答案':
                    return Answer('答案', row[1:])
        raise ValueError("未找到姓名为\"答案\"的标准答案行")

    def _load_students(self, path: str) -> List[Answer]:
        students = []
        with open(path, encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if not row:
                    continue
                if row[0].strip() == '答案':
                    continue
                students.append(Answer(row[0].strip(), row[1:]))
        return students

    def grade_all(self) -> List[dict]:
        results = []
        total_q = self.standard_answer.total
        for stu in self.student_answers:
            comp = stu.compare_with(self.standard_answer)
            corr = comp['correct_count']
            rate = (corr / total_q * 100) if total_q else 0
            corr_str = '[' + ','.join(map(str, comp['correct_nums'])) + ']' if comp['correct_nums'] else '[]'
            wrong_str = '[' + ','.join(map(str, comp['wrong_nums'])) + ']' if comp['wrong_nums'] else '[]'
            results.append({
                '姓名': stu.name,
                '总分': f"{corr}/{total_q}",
                '正确率': f"{rate:.1f}%",
                '正确题序号': corr_str,
                '错题序号': wrong_str
            })
        return results

    def compute_class_summary(self, results: List[dict]) -> dict:
        n = len(results)
        if n == 0:
            return {'姓名': '全班', '总分': '0/0', '正确率': '0.0%', '正确题序号': '/', '错题序号': '/'}
        total_correct = sum(int(r['总分'].split('/')[0]) for r in results)
        avg_correct = total_correct / n
        total_q = self.standard_answer.total
        avg_accuracy = (avg_correct / total_q * 100) if total_q else 0
        return {
            '姓名': '全班',
            '总分': f"{avg_correct:.1f}/{total_q}",
            '正确率': f"{avg_accuracy:.1f}%",
            '正确题序号': '/',
            '错题序号': '/'
        }

    def compute_question_stats(self) -> List[QuestionStats]:
        total_students = len(self.student_answers)
        stats_list = []
        for q_idx in range(self.standard_answer.total):
            correct_ans = self.standard_answer.choices[q_idx]
            correct_count = sum(
                1 for stu in self.student_answers
                if q_idx < len(stu.choices) and stu.choices[q_idx] == correct_ans
            )
            wrong_count = total_students - correct_count
            accuracy = (correct_count / total_students * 100) if total_students else 0
            stats_list.append(QuestionStats(
                question_num=q_idx + 1,
                accuracy=accuracy,
                correct_count=correct_count,
                wrong_count=wrong_count
            ))
        return stats_list

    @staticmethod
    def load_topics(topic_file: str) -> dict:
        """从 topic CSV 加载 {题号: 知识点}"""
        cn_num_map = {
            '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
            '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
            '十一': 11, '十二': 12, '十三': 13, '十四': 14, '十五': 15,
            '十六': 16, '十七': 17, '十八': 18, '十九': 19, '二十': 20,
        }
        topic_map = {}
        with open(topic_file, encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            header = next(reader)
            topic_row = next(reader)
            for col_name, topic in zip(header, topic_row):
                col_clean = col_name.strip().replace('第', '').replace('题', '')
                if col_clean in cn_num_map:
                    q_num = cn_num_map[col_clean]
                    topic_map[q_num] = topic.strip()
                else:
                    num_match = re.search(r'\d+', col_name)
                    if num_match:
                        q_num = int(num_match.group())
                        topic_map[q_num] = topic.strip()
        return topic_map

class ReportGenerator:
    @staticmethod
    def generate_student_report(results: List[dict], class_summary: dict, output_path: str):
        fieldnames = ['姓名', '总分', '正确率', '正确题序号', '错题序号']
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in results:
                writer.writerow(row)
            writer.writerow(class_summary)

    @staticmethod
    def generate_question_report(stats: List[QuestionStats], output_path: str):
        fieldnames = ['题号', '正确率', '正确人数', '错误人数']
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for qs in stats:
                writer.writerow(qs.to_row())

    @staticmethod
    def generate_ai_feedback_report(
        student_results: List[dict],
        topic_map: dict,
        output_path: str
    ):
        rows = []
        total = len(student_results)
        for i, stu in enumerate(student_results, 1):
            name = stu['姓名']
            print(f"  [{i}/{total}] 正在为 {name} 生成反馈...")

            wrong_str = stu['错题序号']
            wrong_nums = [] if wrong_str == '[]' else [int(x) for x in wrong_str.strip('[]').split(',')]
            correct_str = stu['正确题序号']
            correct_nums = [] if correct_str == '[]' else [int(x) for x in correct_str.strip('[]').split(',')]

            correct_topics = []
            for n in correct_nums:
                t = topic_map.get(n, '')
                if t:
                    correct_topics.extend([x.strip() for x in t.split(',')])

            wrong_topics = []
            for n in wrong_nums:
                t = topic_map.get(n, '')
                if t:
                    wrong_topics.extend([x.strip() for x in t.split(',')])

            print(f"  [DEBUG] {name} | 正确知识点: {correct_topics} | 错误知识点: {wrong_topics}")

            feedback = generate_feedback(name, correct_nums, wrong_nums, correct_topics, wrong_topics)

            rows.append({
                '学生姓名': name,
                '错题序号': wrong_str,
                '反馈': feedback
            })

        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=['学生姓名', '错题序号', '反馈'])
            writer.writeheader()
            writer.writerows(rows)