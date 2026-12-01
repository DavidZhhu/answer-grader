from grader import Grader, ReportGenerator

if __name__ == '__main__':
    day = "11"
    ANSWER_CSV = f'input_files/DAY{day}/answer_day{day}.csv'
    STUDENT_CSV = f'input_files/DAY{day}/students_day{day}.csv'
    TOPIC_CSV = f'input_files/DAY{day}/topics_day{day}.csv'

    OUTPUT_STUDENT = f'output_files/DAY{day}/report_day{day}.csv'
    OUTPUT_QUESTION = f'output_files/DAY{day}/question_stats_day{day}.csv'
    OUTPUT_FEEDBACK = f'output_files/DAY{day}/feedback_day{day}.csv'

    # 1. 批改
    grader = Grader(ANSWER_CSV, STUDENT_CSV)
    student_results = grader.grade_all()
    class_summary = grader.compute_class_summary(student_results)
    question_stats = grader.compute_question_stats()

    # 2. 生成原有两份报告
    ReportGenerator.generate_student_report(student_results, class_summary, OUTPUT_STUDENT)
    ReportGenerator.generate_question_report(question_stats, OUTPUT_QUESTION)

    # 3. 加载知识点 CSV
    topic_map = grader.load_topics(TOPIC_CSV)

    # 4. 生成 AI 反馈报告
    print("正在生成个性化反馈...")
    ReportGenerator.generate_ai_feedback_report(student_results, topic_map, OUTPUT_FEEDBACK)

    print(f"学生报告：{OUTPUT_STUDENT}")
    print(f"题目统计：{OUTPUT_QUESTION}")
    print(f"AI反馈报告：{OUTPUT_FEEDBACK}")