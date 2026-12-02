'''
Student Success and Early Intervention System
CS 3080 Python Final Project
'''

import csv
from collections import Counter
import numpy as np

from student import load_students, PRE_FINAL_CATEGORIES
from analysis import (ASSUMED_PROJECT, TARGET_GRADE, get_regression_data,
                      fit_regression, predict_exam, get_pre_exam_points,
                      project_course_grade, required_final_exam, format_exam_goal)
from support import classify_support, get_recommendations, create_outreach_message
from reporting import save_outreach_messages


# Test support classifications and outreach
def main():
    try:
        current = load_students("students.csv")
        historical = load_students("historical_grades.csv")

        print("Academic Support Test - Synthetic Data")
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

        print("\nCurrent student academic support:")
        counts = Counter()
        messages = []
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

            print(f"\n{student.student_id}")
            print("  Current grade:", "N/A" if grade is None else f"{grade:.2f}%")
            print("  Estimated exam:", "N/A" if prediction is None else f"{prediction:.2f}%")
            if prediction is not None and (grade < min(x_train) or grade > max(x_train)):
                print("  Outside training range / less reliable estimate")

            if project is not None:
                label = "Assumed project" if student.grades["project"] == "" else "Actual project"
                print(f"  {label}: {project:.2f}%")
            print("  Projected course grade:", "N/A" if projected is None else f"{projected:.2f}%")
            print(f"  Exam needed for {TARGET_GRADE:.2f}%: {format_exam_goal(required)}")
            print("  Missing assignments:", student.count_missing_assignments())
            print("  Missing assessments:", student.count_missing_assessments())
            print("  Support category:", category)
            print("  Reasons:", "; ".join(reasons))
            print("  Recommendations:", "; ".join(recommendations))

        print("\nAcademic Support Summary")
        for category in ("Priority Academic Outreach", "Follow-Up Recommended",
                         "On Track", "Insufficient Information"):
            print(f"{category}: {counts[category]}")

        filename = save_outreach_messages(messages)
        print("\nSimulated outreach drafts:", len(messages))
        print("Saved to:", filename)
        print("No messages sent.")

    except (OSError, ValueError, csv.Error) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
