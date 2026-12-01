from grader import Grader, ReportGenerator

if __name__ == '__main__':
    day = "11"
    ANSWER_CSV = f'input_files/DAY{day}/answer_day{day}.csv'
    STUDENT_CSV = f'input_files/DAY{day}/students_day{day}.csv'
    TOPIC_CSV = f'input_files/DAY{day}/topics_day{day}.csv'

    OUTPUT_STUDENT = f'output_files/DAY{day}/report_day{day}.csv'
    OUTPUT_QUESTION = f'output_files/DAY{day}/question_stats_day{day}.csv'
    OUTPUT_FEEDBACK = f'output_files/DAY{day}/feedback_day{day}.csv'

    # 1. Grade
    grader = Grader(ANSWER_CSV, STUDENT_CSV)
    student_results = grader.grade_all()
    class_summary = grader.compute_class_summary(student_results)
    question_stats = grader.compute_question_stats()

    # 2. Generate the two original reports
    ReportGenerator.generate_student_report(student_results, class_summary, OUTPUT_STUDENT)
    ReportGenerator.generate_question_report(question_stats, OUTPUT_QUESTION)

    # 3. Load the topics CSV
    topic_map = grader.load_topics(TOPIC_CSV)

    # 4. Generate the AI feedback report
    print("Generating personalized feedback...")
    ReportGenerator.generate_ai_feedback_report(student_results, topic_map, OUTPUT_FEEDBACK)

    print(f"Student report: {OUTPUT_STUDENT}")
    print(f"Question stats: {OUTPUT_QUESTION}")
    print(f"AI feedback report: {OUTPUT_FEEDBACK}")