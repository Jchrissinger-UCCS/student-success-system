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


# Test CSV loading
def main():
    try:
        current = load_students("students.csv")
        historical = load_students("historical_grades.csv")

        print("CSV Loading Test")
        print("Current students:", len(current))
        print("Historical students:", len(historical))
        print("Total students:", len(current) + len(historical))

        student = current[-1]

        print("\nSample current student:")
        print(student)
        print("Assignment 1:", student.grades["assignment_1"])
        print("Assignment 3:", student.grades["assignment_3"])
        print("Project pending:", student.grades["project"] == "")
        print("Assessments loaded:", len(student.grades))

    except (OSError, ValueError, csv.Error) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
