
import math
import numpy as np

from student import CATEGORIES, WEIGHTS, PRE_FINAL_CATEGORIES

# Project assumption and target grade
ASSUMED_PROJECT = 85.0
TARGET_GRADE = 70.0


# Get data for linear regression
def get_regression_data(students):
    x = []
    y = []

    # x = pre-final grade, y = actual final exam score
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
    # Need at least two matching pairs
    if len(x) < 2 or len(x) != len(y):
        raise ValueError("Insufficient regression data")

    # Check for invalid numbers
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("Invalid regression data")

    # Calculate averages
    x_mean = np.mean(x)
    y_mean = np.mean(y)

    # Avoid dividing by zero if grades are all the same
    denominator = np.sum((x - x_mean) ** 2)
    if np.all(x == x[0]) or denominator == 0:
        raise ValueError("Training grades have no variation")

    # Slope (m)
    m = np.sum((x - x_mean) * (y - y_mean)) / denominator

    # Intercept (b)
    b = y_mean - m * x_mean

    return m, b


# Predict final exam score
def predict_exam(grade, m, b):
    if grade is None:
        return None

    # Linear regression equation: y = mx + b
    prediction = m * grade + b

    # Keep prediction between 0 and 100
    return max(0.0, min(100.0, prediction))


# Calculate weighted points before the final
def get_pre_exam_points(student):
    total = 0

    # Check that earlier coursework is no longer pending
    for category in PRE_FINAL_CATEGORIES:
        for assessment in CATEGORIES[category]:
            if student.grades[assessment] == "":
                return None, None

        grade = student.calculate_category_grade(category)
        if grade is None:
            return None, None

        total += grade * WEIGHTS[category]

    # Assume 85% if the project is not graded yet
    project = student.calculate_category_grade("project")
    if student.grades["project"] == "":
        project = ASSUMED_PROJECT

    if project is None:
        return None, None

    total += project * WEIGHTS["project"]
    return total, project


# Project final course grade
def project_course_grade(student, predicted_exam):
    total, project = get_pre_exam_points(student)
    if total is None:
        return None

    # Use the prediction if the final is not graded yet
    exam = student.calculate_category_grade("final_exam")
    if student.grades["final_exam"] == "":
        exam = predicted_exam

    if exam is None:
        return None

    # Add the weighted final exam grade
    return total + exam * WEIGHTS["final_exam"]


# Calculate exam score needed to reach target grade
def required_final_exam(student):
    total, project = get_pre_exam_points(student)

    # Only calculate if the final is still pending
    if total is None or student.grades["final_exam"] != "":
        return None

    # Required exam = (target - weighted points) / exam weight
    return (TARGET_GRADE - total) / WEIGHTS["final_exam"]


# Round exam goal up
def round_exam_goal(required):
    if required is None:
        return None

    # Remove small floating point errors
    hundredths = round(required * 100, 8)

    # Scores above 100% are not possible
    if hundredths > 10000:
        return None

    # Round up to the nearest hundredth
    return math.ceil(max(0, hundredths)) / 100


# Format exam goal for reports
def format_exam_goal(required):
    if required is None:
        return "N/A"

    goal = round_exam_goal(required)

    if goal is None:
        return "Not attainable through final alone"
    if goal == 0:
        return "0.00% (target attainable with zero)"

    return f"{goal:.2f}%"
