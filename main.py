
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


# Run analysis and save reports
def main():
    try:
        # Load current and historical data
        current = load_students("students.csv")
        historical = load_students("historical_grades.csv")

        # Check for duplicate IDs across both files
        current_ids = {student.student_id for student in current}
        historical_ids = {student.student_id for student in historical}

        # & finds IDs that are in both sets
        if current_ids & historical_ids:
            raise ValueError("Duplicate student ID across current and historical data")

        print("=" * 90)
        print("Student Success and Early Intervention System")
        print("=" * 90)

        print("\nCourse Information")
        print("-" * 90)
        print(f"Target course grade: {TARGET_GRADE:g}%")
        print(f"Assumed pending grade: {ASSUMED_PROJECT:g}%")

        print("\nLinear Regression Results")
        print("-" * 90)

        # Start without a model in case training fails
        m = b = None
        x_train = []

        try:
            # Check that records use the same snapshot
            snapshots = {student.snapshot for student in current + historical}
            if len(snapshots) != 1:
                raise ValueError("Incompatible snapshots")

            # Train on 2021-2024 and save 2025 for testing
            training = [student for student in historical if 2021 <= student.year <= 2024]
            testing = [student for student in historical if student.year == 2025]

            # x = current grade, y = actual final exam score
            x_train, y_train = get_regression_data(training)
            x_test, y_test = get_regression_data(testing)

            if len(x_test) == 0:
                raise ValueError("No testing data")

            # Fit the line using training data only
            m, b = fit_regression(x_train, y_train)

            # Predict exam scores for the testing students
            predictions = np.array([predict_exam(grade, m, b) for grade in x_test])

            # MAE = average absolute prediction error
            mae = np.mean(np.abs(y_test - predictions))

            print(f"{'Training students:':25}{len(training)}")
            print(f"{'Testing students:':25}{len(testing)}")
            print(f"{'Slope:':25}{m:.4f}")
            print(f"{'Intercept:':25}{b:.4f}")
            print(f"{'Average error (MAE):':25}{mae:.2f} percentage points")
            print(f"{'Training range:':25}{min(x_train):.2f}% - {max(x_train):.2f}%")
            print("\nPredicted grades are estimates only.")

        # Keep checking student grades even if predictions are unavailable
        except ValueError as error:
            print("Predictions unavailable:", error)
            m = b = None

        # Store support counts, outreach messages and student results
        counts = Counter()
        messages = []
        results = []

        # Analyze each student
        for student in current:
            # Calculate current grade and estimate final exam
            grade = student.calculate_current_grade(PRE_FINAL_CATEGORIES)
            prediction = predict_exam(grade, m, b) if m is not None else None

            # Calculate projected grade and exam goal
            projected = project_course_grade(student, prediction)
            required = required_final_exam(student)
            _, project = get_pre_exam_points(student)

            # Count missing work once for the support rules and report
            missing_assignments = student.count_missing_assignments()
            missing_work = student.get_missing_assessments()
            missing_assessments = len(missing_work)

            # Determine support category
            category, reasons = classify_support(
                grade, missing_assignments, missing_assessments, prediction)
            recommendations = get_recommendations(student, grade, prediction, category)
            counts[category] += 1

            # Save outreach draft if needed
            message = create_outreach_message(student, grade, prediction, category)
            if message is not None:
                messages.append(message)

            # Check if project grade is actual or assumed
            if project is None:
                project_basis = ""
            elif student.grades["project"] == "":
                project_basis = "Assumed"
            else:
                project_basis = "Actual"

            # Flag predictions outside the training range
            outside_training_range = None
            if prediction is not None:
                outside_training_range = grade < min(x_train) or grade > max(x_train)

            # Save student results for reports
            result = {
                "student_id": student.student_id,
                "year": student.year,
                "semester": student.semester,
                "snapshot": student.snapshot,
                "current_grade": grade,
                "estimated_exam": prediction,
                "project_grade_used": project,
                "project_basis": project_basis,
                "projected_course_grade": projected,
                "target_grade": TARGET_GRADE,
                "required_exam": required,
                "missing_assignments": missing_assignments,
                "missing_assessments": missing_assessments,
                "missing_work": missing_work,
                "support_category": category,
                "reasons": reasons,
                "recommendations": recommendations,
                "outside_training_range": outside_training_range
            }

            # Add category grades
            for group in CATEGORIES:
                result[group + "_grade"] = student.calculate_category_grade(group)

            results.append(result)

        # Print and save results
        print_student_report(results, counts)
        analysis_file = save_student_analysis(results)
        filename = save_outreach_messages(messages)

        print("\nSaved Files")
        print("-" * 90)
        print("Student analysis:", analysis_file)
        print("Outreach messages:", filename)
        print("Simulated outreach drafts:", len(messages))

        # Save charts
        print("\nCharts")
        print("-" * 90)

        historical_chart = plot_historical_trends(historical)

        if historical_chart is not None:
            print("Saved to:", historical_chart)
        else:
            # Remove outdated chart if no completed records are available
            (Path("output") / "historical_trends.png").unlink(missing_ok=True)
            print("Historical trends unavailable: no completed records")

        # Support chart does not need predictions
        print("Saved to:", plot_support_summary(counts))

        if m is not None:
            print("Saved to:", plot_exam_regression(x_train, y_train, x_test, y_test, m, b))
        else:
            # Remove outdated chart if predictions are unavailable
            (Path("output") / "final_exam_regression.png").unlink(missing_ok=True)
            print("Regression chart unavailable")

        print("\n" + "=" * 90)
        print("Analysis Complete")
        print("=" * 90)
        print("No messages sent.")

    # File or data errors stop the program with exit code 1
    except (OSError, ValueError, csv.Error) as error:
        print("Error:", error)
        print("Output files may be incomplete or from a previous run. Do not use them.")
        return 1


# Run main only when this file is run directly
if __name__ == "__main__":
    raise SystemExit(main())
