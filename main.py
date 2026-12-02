'''
Student Success and Early Intervention System
CS 3080 Python Final Project
'''

import csv
import numpy as np

# column names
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

    # Return student information
    def get_summary(self):
        return f"{self.student_id} | {self.semester} {self.year} | Snapshot: {self.snapshot}"

    def __str__(self):
        return self.get_summary()

    # Calculate category grade / exclude excused / pending work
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

    # Calculate weighted grade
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

    # Find missing work
    def get_missing_assessments(self):
        return [assessment for assessment in ASSESSMENTS
                if self.grades[assessment] == "M"]

    # Count missing assignments
    def count_missing_assignments(self):
        return len([assignment for assignment in ASSIGNMENTS
                    if self.grades[assignment] == "M"])

    # Count missing coursework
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


# Get pre-final grades and actual exam scores
def get_regression_data(students):
    x = []
    y = []

    for student in students:
        grade = student.calculate_current_grade(PRE_FINAL_CATEGORIES)
        exam = student.grades["final_exam"]

        if grade is None or not isinstance(exam, (int, float)):
            raise ValueError(f"Incomplete regression data: {student.student_id}")

        x.append(grade)
        y.append(exam)

    return np.array(x), np.array(y)


# Calculate slope and intercept
def fit_regression(x, y):
    if len(x) < 2 or len(x) != len(y):
        raise ValueError("Insufficient regression data")

    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("Invalid regression data")

    x_mean = np.mean(x)
    y_mean = np.mean(y)

    denominator = np.sum((x - x_mean) ** 2)
    if denominator == 0:
        raise ValueError("Training grades have no variation")

    # m = sum((x - x_mean) * (y - y_mean)) / sum((x - x_mean)**2)
    m = np.sum((x - x_mean) * (y - y_mean)) / denominator
    # b = y_mean - m * x_mean
    b = y_mean - m * x_mean

    return m, b


# Predict final exam / keep score between 0 and 100
def predict_exam(grade, m, b):
    if grade is None:
        return None

    return max(0.0, min(100.0, m * grade + b))


# Test regression
def main():
    try:
        current = load_students("students.csv")
        historical = load_students("historical_grades.csv")

        print("Linear Regression Test - Synthetic Data")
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
            for student in current:
                grade = student.calculate_current_grade(PRE_FINAL_CATEGORIES)
                if grade is None:
                    print(f"{student.student_id}: Current grade N/A")
                else:
                    print(f"{student.student_id}: Current grade {grade:.2f}%")
            return

        print("\nCurrent student predictions:")
        for student in current:
            grade = student.calculate_current_grade(PRE_FINAL_CATEGORIES)
            prediction = predict_exam(grade, m, b)

            if prediction is None:
                print(f"{student.student_id}: Prediction N/A")
            else:
                print(f"{student.student_id}: Grade {grade:.2f}% | Estimated exam {prediction:.2f}%")
                if grade < min(x_train) or grade > max(x_train):
                    print("  Outside training range / less reliable estimate")

    except (OSError, ValueError, csv.Error) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
