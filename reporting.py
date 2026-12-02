import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from analysis import format_exam_goal, round_exam_goal
from student import CATEGORIES


# Save simulated outreach drafts / overwrite each run
def save_outreach_messages(messages):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / "outreach_messages.txt"

    # Write mode replaces messages from the previous run
    with open(filename, "w", encoding="utf-8") as file:
        file.write("SIMULATED OUTREACH - FICTIONAL STUDENT DATA\n")
        file.write("Drafts for human review only. No messages sent.\n")
        file.write(f"Total drafts: {len(messages)}\n")

        for message in messages:
            file.write("\n" + "-" * 60 + "\n\n")
            file.write(message + "\n")

    return filename


# Display students in this order
SUPPORT_CATEGORIES = ("Priority Academic Outreach", "Follow-Up Recommended",
                      "On Track", "Insufficient Information")


# Format percentages for terminal output
def format_percent(value):
    return "N/A" if value is None else f"{value:.2f}%"


# Sort by support category / lowest grade first
def sort_results(results):
    # Sort by category, then grade, then ID if grades match
    # Use 101 for missing grades so they sort after numeric grades
    return sorted(results, key=lambda row: (
        SUPPORT_CATEGORIES.index(row["support_category"]),
        row["current_grade"] if row["current_grade"] is not None else 101,
        row["student_id"]))


# Print class summary and student results
def print_student_report(results, counts):
    # Only include available grades in the class average
    grades = [row["current_grade"] for row in results if row["current_grade"] is not None]
    average = sum(grades) / len(grades) if grades else None
    # Count students in the two outreach categories
    flagged = counts[SUPPORT_CATEGORIES[0]] + counts[SUPPORT_CATEGORIES[1]]
    print("\nAcademic Support Summary")
    print("Current students:", len(results))
    print("Class average (available grades):", format_percent(average))
    for category in SUPPORT_CATEGORIES:
        print(f"{category}: {counts[category]}")
    print("Students flagged for outreach:", flagged)

    # Show a short overview for all students
    print("\nStudent Overview - Fictional Data")
    print(f"{'Student ID':<17} {'Current':>8} {'Exam est.':>10} {'Projected':>10} {'Missing':>7}  Support")
    for row in sort_results(results):
        print(f"{row['student_id']:<17} {format_percent(row['current_grade']):>8} "
              f"{format_percent(row['estimated_exam']):>10} "
              f"{format_percent(row['projected_course_grade']):>10} "
              f"{row['missing_assessments']:>7}  {row['support_category']}")

    # Show the full results and recommendations for each student
    print("\nIndividual Student Analysis")
    for row in sort_results(results):
        print(f"\n{row['student_id']} | {row['support_category']}")
        print("  Current grade:", format_percent(row["current_grade"]))
        print("  Estimated exam:", format_percent(row["estimated_exam"]))
        if row["outside_training_range"]:
            print("  Outside training range / less reliable estimate")
        print("  Project grade used:", format_percent(row["project_grade_used"]), row["project_basis"])
        print("  Projected course grade:", format_percent(row["projected_course_grade"]))
        print(f"  Exam needed for {row['target_grade']:.2f}%: {format_exam_goal(row['required_exam'])}")
        print("  Missing assignments:", row["missing_assignments"])
        print("  Missing assessments:", row["missing_assessments"])
        print("  Missing work:", ", ".join(row["missing_work"]) or "None")
        print("  Reasons:", "; ".join(row["reasons"]))
        print("  Recommendations:", "; ".join(row["recommendations"]))


# Save all student results to CSV
def save_student_analysis(results):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / "student_analysis.csv"
    # Column names for the results CSV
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
            # Copy the dictionary so formatting does not change the original results
            row = result.copy()
            required = row["required_exam"]
            row["exam_goal"] = format_exam_goal(required)
            # Leave impossible or unavailable exam scores blank
            row["required_exam"] = round_exam_goal(required)
            # Format numbers and turn lists into text for the CSV
            for field in fields:
                value = row[field]
                if isinstance(value, float):
                    row[field] = f"{value:.2f}"
                elif isinstance(value, list):
                    row[field] = "; ".join(value)
            writer.writerow(row)
    return filename



# Save chart / close figure
def save_chart(name):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / name
    plt.tight_layout()
    plt.savefig(filename, dpi=200)
    # Close the figure after saving so it does not stay open
    plt.close()
    return filename


# Calculate historical semester averages
def plot_historical_trends(historical):
    # Get unique semesters and sort by year, then Spring before Fall
    terms = sorted({(student.year, student.semester) for student in historical},
                   key=lambda term: (term[0], term[1] == "Fall"))
    labels = []
    course_averages = []
    exam_averages = []

    for year, semester in terms:
        course_grades = []
        exam_grades = []
        # Only use students from the semester we are averaging
        for student in historical:
            if student.year != year or student.semester != semester:
                continue

            # Use completed historical grades only
            if any(grade == "" for grade in student.grades.values()):
                continue
            if any(student.calculate_category_grade(group) is None for group in CATEGORIES):
                continue
            if not isinstance(student.grades["final_exam"], (int, float)):
                continue

            course_grades.append(student.calculate_current_grade())
            exam_grades.append(student.grades["final_exam"])

        # Save averages only if there are completed grades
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
    # Use the same category order for labels and counts
    values = [counts[category] for category in SUPPORT_CATEGORIES]

    plt.figure(figsize=(9, 5))
    bars = plt.bar(labels, values, color=["#b95551", "#c58c2c", "#38866c", "#888888"])
    plt.bar_label(bars)
    plt.title("Academic Support Summary - Synthetic Data")
    plt.ylabel("Number of students")
    plt.yticks(range(max(values) + 1))
    plt.ylim(0, max(values) + 1)
    return save_chart("support_summary.png")


# Plot training data, testing data and regression line
def plot_exam_regression(x_train, y_train, x_test, y_test, m, b):
    # Use the training range for the fitted line
    x_line = np.linspace(min(x_train), max(x_train), 100)
    # Calculate the y values using the fitted slope and intercept
    y_line = m * x_line + b

    plt.figure(figsize=(8, 5))
    # Show training and testing points separately with the fitted line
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

