import csv
import math
from pathlib import Path

from analysis import format_exam_goal


# Save simulated outreach drafts / overwrite each run
def save_outreach_messages(messages):
    output = Path("output")
    output.mkdir(exist_ok=True)
    filename = output / "outreach_messages.txt"

    with open(filename, "w", encoding="utf-8") as file:
        file.write("SIMULATED OUTREACH - SYNTHETIC STUDENT DATA\n")
        file.write("Drafts for human review only. No messages sent.\n")
        file.write(f"Total drafts: {len(messages)}\n")

        for message in messages:
            file.write("\n" + "-" * 60 + "\n\n")
            file.write(message + "\n")

    return filename


SUPPORT_CATEGORIES = ("Priority Academic Outreach", "Follow-Up Recommended",
                      "On Track", "Insufficient Information")


# Format percentages for terminal output
def format_percent(value):
    return "N/A" if value is None else f"{value:.2f}%"


# Sort by support category / lowest grade first
def sort_results(results):
    return sorted(results, key=lambda row: (
        SUPPORT_CATEGORIES.index(row["support_category"]),
        row["current_grade"] if row["current_grade"] is not None else 101,
        row["student_id"]))


# Print class summary and student results
def print_student_report(results, counts):
    grades = [row["current_grade"] for row in results if row["current_grade"] is not None]
    average = sum(grades) / len(grades) if grades else None
    flagged = counts[SUPPORT_CATEGORIES[0]] + counts[SUPPORT_CATEGORIES[1]]
    print("\nAcademic Support Summary")
    print("Current students:", len(results))
    print("Class average (available grades):", format_percent(average))
    for category in SUPPORT_CATEGORIES:
        print(f"{category}: {counts[category]}")
    print("Students flagged for outreach:", flagged)

    print("\nStudent Overview - Synthetic Data")
    print(f"{'Student ID':<17} {'Current':>8} {'Exam est.':>10} {'Projected':>10} {'Missing':>7}  Support")
    for row in sort_results(results):
        print(f"{row['student_id']:<17} {format_percent(row['current_grade']):>8} "
              f"{format_percent(row['estimated_exam']):>10} "
              f"{format_percent(row['projected_course_grade']):>10} "
              f"{row['missing_assessments']:>7}  {row['support_category']}")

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
            row = result.copy()
            required = row["required_exam"]
            row["exam_goal"] = format_exam_goal(required)
            # Leave impossible or unavailable exam scores blank
            row["required_exam"] = (math.ceil(max(0, required) * 100) / 100
                                    if required is not None and required <= 100 else None)
            for field in fields:
                value = row[field]
                if isinstance(value, float):
                    row[field] = f"{value:.2f}"
                elif isinstance(value, list):
                    row[field] = "; ".join(value)
            writer.writerow(row)
    return filename

