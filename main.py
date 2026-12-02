'''
Student Success and Early Intervention System
CS 3080 Python Final Project
'''

import csv

# Assessment column names
ASSIGNMENTS = [f"assignment_{i}" for i in range(1, 6)]
QUIZZES = [f"quiz_{i}" for i in range(1, 14)]
ASSESSMENTS = ASSIGNMENTS + QUIZZES + ["midterm", "project", "final_exam"]
COLUMNS = ["student_id", "year", "semester", "snapshot"] + ASSESSMENTS

# Course categories and weights
CATEGORIES = {
    "assignments": ASSIGNMENTS,
    "quizzes": QUIZZES,
    "midterm": ["midterm"],
    "project": ["project"],
    "final_exam": ["final_exam"]
}

WEIGHTS = {
    "assignments": 0.30,
    "quizzes": 0.20,
    "midterm": 0.15,
    "project": 0.10,
    "final_exam": 0.25
}

PRE_FINAL_CATEGORIES = ["assignments", "quizzes", "midterm"]


# Student class
class Student:
    def __init__(self, student_id, year, semester, snapshot, grades):
        self.student_id = student_id
        self.year = year
        self.semester = semester
        self.snapshot = snapshot
        self.grades = grades

    # Return basic student information
    def get_summary(self):
        return f"{self.student_id} | {self.semester} {self.year} | Snapshot: {self.snapshot}"

    def __str__(self):
        return self.get_summary()

    # Calculate category grade / exclude excused and pending work
    def calculate_category_grade(self, category):
        earned = 0
        possible = 0
        points = 5 if category == "quizzes" else 100

        for assessment in CATEGORIES[category]:
            grade = self.grades[assessment]

            if grade in ("EX", ""):
                continue

            possible += points

            if grade != "M":
                earned += grade

        if possible == 0:
            return None

        # Category percent = earned / possible * 100
        return earned / possible * 100

    # Calculate weighted grade using available categories
    def calculate_current_grade(self, categories=None):
        if categories is None:
            categories = CATEGORIES

        total = 0
        available_weight = 0

        for category in categories:
            grade = self.calculate_category_grade(category)

            if grade is not None:
                total += grade * WEIGHTS[category]
                available_weight += WEIGHTS[category]

        if available_weight == 0:
            return None

        # Current grade = weighted total / available weight
        return total / available_weight

    # Find confirmed missing work
    def get_missing_assessments(self):
        return [assessment for assessment in ASSESSMENTS
                if self.grades[assessment] == "M"]

    # Count missing assignments only
    def count_missing_assignments(self):
        return len([assignment for assignment in ASSIGNMENTS
                    if self.grades[assignment] == "M"])

    # Count all missing coursework
    def count_missing_assessments(self):
        return len(self.get_missing_assessments())


# Convert CSV grades / check valid range
def parse_grade(value, possible_points):
    value = value.strip().upper()

    if value in ("M", "EX", ""):
        return value

    grade = float(value)

    if not 0 <= grade <= possible_points:
        raise ValueError(f"Invalid grade: {value} (out of {possible_points})")

    return grade


# Read CSV / create list of student objects
def load_students(filename):
    students = []
    student_ids = set()

    with open(filename, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{filename}: Incorrect CSV columns")

        for row in reader:
            try:
                if None in row or None in row.values():
                    raise ValueError("Incorrect number of columns")

                student_id = row["student_id"].strip()

                if not student_id or student_id in student_ids:
                    raise ValueError("Empty or duplicate student ID")

                year = int(row["year"])
                semester = row["semester"].strip()
                snapshot = row["snapshot"].strip()

                if semester not in ("Spring", "Fall") or not snapshot:
                    raise ValueError("Invalid semester or snapshot")

                grades = {}

                for assessment in ASSESSMENTS:
                    possible_points = 5 if assessment in QUIZZES else 100
                    grades[assessment] = parse_grade(row[assessment], possible_points)

                student = Student(student_id, year, semester, snapshot, grades)

                students.append(student)
                student_ids.add(student_id)

            except ValueError as error:
                raise ValueError(f"{filename}, line {reader.line_num}: {error}")

    return students


# Test grade calculations
def main():
    try:
        current = load_students("students.csv")
        historical = load_students("historical_grades.csv")

        print("Grade Calculation Test")
        print("Current students:", len(current))
        print("Historical students:", len(historical))

        student = current[-1]
        print("\n", student, sep="")

        for category in CATEGORIES:
            grade = student.calculate_category_grade(category)

            if grade is None:
                print(f"{category}: N/A")
            else:
                print(f"{category}: {grade:.2f}%")

        grade = student.calculate_current_grade()
        if grade is None:
            print("Current grade: N/A")
        else:
            print(f"Current grade: {grade:.2f}%")

        print("Missing assignments:", student.count_missing_assignments())
        print("Missing assessments:", student.count_missing_assessments())
        print("Missing work:", student.get_missing_assessments())

    except (OSError, ValueError, csv.Error) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
