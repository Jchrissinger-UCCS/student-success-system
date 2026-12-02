
import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from analysis import format_exam_goal, round_exam_goal
from student import CATEGORIES


# Order of support categories
SUPPORT_CATEGORIES = (
    "Priority Academic Outreach",
    "Follow-Up Recommended",
    "On Track",
    "Insufficient Information"
)


# Save simulated outreach drafts
def save_outreach_messages(messages):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / "outreach_messages.txt"

    # Overwrite messages from the previous run
    with open(filename, "w", encoding="utf-8") as file:
        file.write("SIMULATED OUTREACH - FICTIONAL STUDENT DATA\n")
        file.write("Drafts for human review only. No messages sent.\n")
        file.write(f"Total drafts: {len(messages)}\n")

        for message in messages:
            file.write("\n" + "-" * 60 + "\n\n")
            file.write(message + "\n")

    return filename


# Format percentages
def format_percent(value):
    return "N/A" if value is None else f"{value:.2f}%"


# Sort by support category, grade and student ID
def sort_results(results):
    # Use 101 to place unavailable grades last within each category
    return sorted(results, key=lambda row: (
        SUPPORT_CATEGORIES.index(row["support_category"]),
        row["current_grade"] if row["current_grade"] is not None else 101,
        row["student_id"]))


# Print class summary and student results
def print_student_report(results, counts):
    # Only include available grades
    grades = [row["current_grade"] for row in results if row["current_grade"] is not None]
    average = sum(grades) / len(grades) if grades else None

    # Total students flagged for outreach
    flagged = counts[SUPPORT_CATEGORIES[0]] + counts[SUPPORT_CATEGORIES[1]]

    # Sort once for both reports
    sorted_results = sort_results(results)

    print("\n" + "=" * 90)
    print("ACADEMIC SUPPORT SUMMARY")
    print("=" * 90)

    print(f"{'Current students:':35}{len(results)}")
    print(f"{'Class average (available grades):':35}{format_percent(average)}")
    print()

    for category in SUPPORT_CATEGORIES:
        print(f"{category + ':':35}{counts[category]}")

    print("-" * 90)
    print(f"{'Students flagged for outreach:':35}{flagged}")

    # Overview of all students
    print("\n" + "=" * 90)
    print("STUDENT OVERVIEW - FICTIONAL DATA")
    print("=" * 90)

    print(f"{'Student ID':<17} {'Current':>8} {'Exam est.':>10} "
          f"{'Projected':>10} {'Missing':>7}  Support")
    print("-" * 90)

    for row in sorted_results:
        print(f"{row['student_id']:<17} {format_percent(row['current_grade']):>8} "
              f"{format_percent(row['estimated_exam']):>10} "
              f"{format_percent(row['projected_course_grade']):>10} "
              f"{row['missing_assessments']:>7}  {row['support_category']}")

    # Full results for each student
    print("\n" + "=" * 90)
    print("INDIVIDUAL STUDENT ANALYSIS")
    print("=" * 90)

    for row in sorted_results:
        print(f"\n{row['student_id']} | {row['support_category']}")
        print("-" * 90)

        print(f"  {'Current grade:':30}{format_percent(row['current_grade'])}")
        print(f"  {'Estimated exam:':30}{format_percent(row['estimated_exam'])}")

        if row["outside_training_range"]:
            print("  Outside training range / less reliable estimate")

        print(f"  {'Project grade used:':30}{format_percent(row['project_grade_used'])} {row['project_basis']}")
        print(f"  {'Projected course grade:':30}{format_percent(row['projected_course_grade'])}")

        # Display the exam goal
        target = f"Exam needed for {row['target_grade']:.2f}%:"
        print(f"  {target:30}{format_exam_goal(row['required_exam'])}")

        print()
        print(f"  {'Missing assignments:':30}{row['missing_assignments']}")
        print(f"  {'Missing assessments:':30}{row['missing_assessments']}")
        print(f"  {'Missing work:':30}{', '.join(row['missing_work']) or 'None'}")

        print("\n  Reasons:")
        for reason in row["reasons"]:
            print("    -", reason)

        print("\n  Recommendations:")
        for recommendation in row["recommendations"]:
            print("    -", recommendation)

    print("\n" + "=" * 90)


# Save student results to CSV
def save_student_analysis(results):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / "student_analysis.csv"

    # CSV column names
    fields = ["student_id", "year", "semester", "snapshot", "assignments_grade",
              "quizzes_grade", "midterm_grade", "project_grade", "final_exam_grade",
              "current_grade", "estimated_exam", "outside_training_range",
              "project_grade_used", "project_basis", "projected_course_grade",
              "target_grade", "required_exam", "exam_goal", "missing_assignments",
              "missing_assessments", "missing_work", "support_category", "reasons",
              "recommendations"]

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for result in sort_results(results):
            # Copy results before formatting
            row = result.copy()
            required = row["required_exam"]
            row["exam_goal"] = format_exam_goal(required)

            # Leave impossible or unavailable scores blank
            row["required_exam"] = round_exam_goal(required)

            # Format numbers and lists for the CSV
            for field in fields:
                value = row[field]

                if isinstance(value, float):
                    row[field] = f"{value:.2f}"
                elif isinstance(value, list):
                    row[field] = "; ".join(value)

            writer.writerow(row)

    return filename


# Save and close chart
def save_chart(name):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / name

    plt.tight_layout()
    plt.savefig(filename, dpi=200)
    plt.close()

    return filename


# Calculate historical semester averages
def plot_historical_trends(historical):
    # Sort by year, with Spring before Fall
    terms = sorted({(student.year, student.semester) for student in historical},
                   key=lambda term: (term[0], term[1] == "Fall"))

    labels = []
    course_averages = []
    exam_averages = []

    for year, semester in terms:
        course_grades = []
        exam_grades = []

        for student in historical:
            # Only include students from this semester
            if student.year != year or student.semester != semester:
                continue

            # Only use completed historical grades
            if any(grade == "" for grade in student.grades.values()):
                continue
            if any(student.calculate_category_grade(group) is None for group in CATEGORIES):
                continue
            if not isinstance(student.grades["final_exam"], (int, float)):
                continue

            course_grades.append(student.calculate_current_grade())
            exam_grades.append(student.grades["final_exam"])

        # Calculate averages if grades are available
        if course_grades:
            labels.append(f"{semester} {year}")
            course_averages.append(np.mean(course_grades))
            exam_averages.append(np.mean(exam_grades))

    if not labels:
        return None

    # Make historical grade chart
    plt.figure(figsize=(10, 5))
    plt.plot(labels, course_averages, marker="o", label="Average final course grade")
    plt.plot(labels, exam_averages, marker="s", label="Average final exam score")
    plt.title("Historical Semester Trends - Synthetic Data")
    plt.xlabel("Semester")
    plt.ylabel("Average grade (%)")
    plt.ylim(0, 100)
    plt.xticks(rotation=45, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.legend()

    return save_chart("historical_trends.png")


# Make academic support chart
def plot_support_summary(counts):
    labels = ["Priority Academic\nOutreach", "Follow-Up\nRecommended", "On Track",
              "Insufficient\nInformation"]

    values = [counts[category] for category in SUPPORT_CATEGORIES]

    plt.figure(figsize=(9, 5))
    bars = plt.bar(labels, values, color=["#b95551", "#c58c2c", "#38866c", "#888888"])
    plt.bar_label(bars)
    plt.title("Academic Support Summary - Synthetic Data")
    plt.ylabel("Number of students")
    plt.yticks(range(max(values) + 1))
    plt.ylim(0, max(values) + 1)

    return save_chart("support_summary.png")


# Make regression chart
def plot_exam_regression(x_train, y_train, x_test, y_test, m, b):
    # Calculate regression line using y = mx + b
    x_line = np.linspace(min(x_train), max(x_train), 100)
    y_line = m * x_line + b

    plt.figure(figsize=(8, 5))

    # Plot training data, testing data and regression line
    plt.scatter(x_train, y_train, alpha=0.7, label="Training data (2021-2024)")
    plt.scatter(x_test, y_test, marker="x", label="Testing data (2025)")
    plt.plot(x_line, y_line, color="black", label="Regression line (training only)")
    plt.xlabel("Pre-final weighted grade (%)")
    plt.ylabel("Actual final exam score (%)")
    plt.title("Final Exam Regression - Synthetic Data")
    plt.xlim(0, 100)
    plt.ylim(0, 105)
    plt.yticks(range(0, 101, 20))
    plt.grid(alpha=0.2)
    plt.legend()

    return save_chart("final_exam_regression.png")
