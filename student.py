
import csv

# CSV column names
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

# Categories used before the final exam and project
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

    # Calculate category grade
    def calculate_category_grade(self, category):
        earned = 0
        possible = 0

        # Quizzes are out of 5, everything else is out of 100
        points = 5 if category == "quizzes" else 100

        for assessment in CATEGORIES[category]:
            grade = self.grades[assessment]

            # Skip excused (EX) and ungraded work (blank)
            if grade in ("EX", ""):
                continue

            possible += points

            # Missing work (M) counts as zero
            if grade != "M":
                earned += grade

        # No graded work in this category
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

            # Only include categories with grades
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

    # Count all missing work
    def count_missing_assessments(self):
        return len(self.get_missing_assessments())


# Convert and check grades
def parse_grade(value, possible_points):
    # Remove extra spaces and capitalize letter codes
    value = value.strip().upper()

    if value in ("M", "EX", ""):
        return value

    grade = float(value)

    if not 0 <= grade <= possible_points:
        raise ValueError(f"Invalid grade: {value} (out of {possible_points})")

    return grade


# Load student data from CSV
def load_students(filename):
    students = []
    student_ids = set()

    with open(filename, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        # Check CSV column names and order
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{filename}: Incorrect CSV columns")

        for row in reader:
            try:
                # Check for extra or missing fields
                if None in row or None in row.values():
                    raise ValueError("Incorrect number of columns")

                student_id = row["student_id"].strip()

                # Check for empty or duplicate IDs
                if not student_id or student_id in student_ids:
                    raise ValueError("Empty or duplicate student ID")

                year = int(row["year"])
                semester = row["semester"].strip()
                snapshot = row["snapshot"].strip()

                if semester not in ("Spring", "Fall") or not snapshot:
                    raise ValueError("Invalid semester or snapshot")

                # Read grades into a dictionary
                grades = {}

                for assessment in ASSESSMENTS:
                    possible_points = 5 if assessment in QUIZZES else 100
                    grades[assessment] = parse_grade(row[assessment], possible_points)

                # Create and save student object
                student = Student(student_id, year, semester, snapshot, grades)

                students.append(student)
                student_ids.add(student_id)

            # Show the file and line number if there is an error
            except ValueError as error:
                raise ValueError(f"{filename}, line {reader.line_num}: {error}")

    return students
