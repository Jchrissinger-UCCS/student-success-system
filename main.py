'''
Student Success and Early Intervention System
CS 3080 Python Final Project
'''

import csv
from collections import Counter
from pathlib import Path
import numpy as np

from student import load_students, PRE_FINAL_CATEGORIES, CATEGORIES
from analysis import (ASSUMED_PROJECT, TARGET_GRADE, get_regression_data,
                      fit_regression, predict_exam, get_pre_exam_points,
                      project_course_grade, required_final_exam)
from support import classify_support, get_recommendations, create_outreach_message
from reporting import (save_outreach_messages, save_student_analysis,
                       print_student_report, plot_historical_trends,
                       plot_support_summary, plot_exam_regression)


# Run student analysis and save reports
def main():
    try:
        current = load_students("students.csv")
        historical = load_students("historical_grades.csv")

        # Check for duplicate student IDs across both files
        current_ids = {student.student_id for student in current}
        historical_ids = {student.student_id for student in historical}
        if current_ids & historical_ids:
            raise ValueError("Duplicate student ID across current and historical data")

        print("Student Success and Early Intervention System")
        print("Synthetic data only / academic support demonstration")
        print("Snapshot:", ", ".join(sorted({student.snapshot for student in current})))
        print("Current grade and model input: assignments, quizzes and midterm")
        print("Estimates are for planning, not guaranteed outcomes.")
        print(f"Assumed project grade (if pending): {ASSUMED_PROJECT:.2f}%")
        print(f"Target course grade: {TARGET_GRADE:.2f}%")
        m = b = None
        x_train = []
        try:
            # Check that records use the same snapshot
            snapshots = {student.snapshot for student in current + historical}
            if len(snapshots) != 1:
                raise ValueError("Incompatible snapshots")

            training = [student for student in historical if 2021 <= student.year <= 2024]
            testing = [student for student in historical if student.year == 2025]

            x_train, y_train = get_regression_data(training)
            x_test, y_test = get_regression_data(testing)

            if len(x_test) == 0:
                raise ValueError("No testing data")

            m, b = fit_regression(x_train, y_train)
            predictions = np.array([predict_exam(grade, m, b) for grade in x_test])

            # MAE = average absolute prediction error
            mae = np.mean(np.abs(y_test - predictions))

            print("Training students:", len(training))
            print("Testing students:", len(testing))
            print(f"Slope: {m:.4f}")
            print(f"Intercept: {b:.4f}")
            print(f"Testing MAE: {mae:.2f} percentage points")
            print(f"Training grade range: {min(x_train):.2f}% - {max(x_train):.2f}%")

        except ValueError as error:
            print("Predictions unavailable:", error)
            m = b = None

        counts = Counter()
        messages = []
        results = []
        for student in current:
            grade = student.calculate_current_grade(PRE_FINAL_CATEGORIES)
            prediction = predict_exam(grade, m, b) if m is not None else None
            projected = project_course_grade(student, prediction)
            required = required_final_exam(student)
            total, project = get_pre_exam_points(student)
            category, reasons = classify_support(
                grade, student.count_missing_assignments(),
                student.count_missing_assessments(), prediction)
            recommendations = get_recommendations(student, grade, prediction, category)
            counts[category] += 1

            message = create_outreach_message(student, grade, prediction, category)
            if message is not None:
                messages.append(message)

            # Save student results for reports
            result = {
                "student_id": student.student_id,
                "year": student.year,
                "semester": student.semester,
                "snapshot": student.snapshot,
                "current_grade": grade,
                "estimated_exam": prediction,
                "project_grade_used": project,
                "project_basis": ("Assumed" if student.grades["project"] == "" else "Actual") if project is not None else "",
                "projected_course_grade": projected,
                "target_grade": TARGET_GRADE,
                "required_exam": required,
                "missing_assignments": student.count_missing_assignments(),
                "missing_assessments": student.count_missing_assessments(),
                "missing_work": student.get_missing_assessments(),
                "support_category": category,
                "reasons": reasons,
                "recommendations": recommendations,
                "outside_training_range": (grade < min(x_train) or grade > max(x_train)) if prediction is not None else None
            }
            for group in CATEGORIES:
                result[group + "_grade"] = student.calculate_category_grade(group)
            results.append(result)

        print_student_report(results, counts)
        analysis_file = save_student_analysis(results)
        filename = save_outreach_messages(messages)
        print("\nStudent analysis saved to:", analysis_file)
        print("\nSimulated outreach drafts:", len(messages))
        print("Saved to:", filename)
        print("No messages sent.")

        # Save charts / skip regression chart if model is unavailable
        print("\nCharts:")
        historical_chart = plot_historical_trends(historical)
        if historical_chart is not None:
            print("Saved to:", historical_chart)
        else:
            # Remove outdated chart if no completed records are available
            (Path("output") / "historical_trends.png").unlink(missing_ok=True)
            print("Historical trends unavailable: no completed records")
        print("Saved to:", plot_support_summary(counts))
        if m is not None:
            print("Saved to:", plot_exam_regression(x_train, y_train, x_test, y_test, m, b))
        else:
            # Remove outdated chart if predictions are unavailable
            (Path("output") / "final_exam_regression.png").unlink(missing_ok=True)
            print("Regression chart unavailable")

    except (OSError, ValueError, csv.Error) as error:
        print("Error:", error)
        print("Output files may be incomplete or from a previous run. Do not use them.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
