import math

# Compare thresholds / account for floating point precision
def below_threshold(value, threshold):
    # Treat grades very close to the cutoff as equal to it
    return value < threshold and not math.isclose(value, threshold, rel_tol=0, abs_tol=1e-9)


# Determine support category and reasons
def classify_support(grade, missing_assignments, missing_assessments, prediction):
    # Cannot assign a support category without a grade
    if grade is None:
        return "Insufficient Information", ["No graded work available"]

    # Check the three grade cutoffs used in this project
    reasons = []
    low_grade = below_threshold(grade, 75)
    very_low_grade = below_threshold(grade, 60)
    low_exam = prediction is not None and below_threshold(prediction, 70)

    # Save all reasons the student may need support
    if very_low_grade:
        reasons.append("Current grade below 60%")
    elif low_grade:
        reasons.append("Current grade below 75%")

    if missing_assignments >= 2:
        reasons.append("Two or more missing assignments")
    if missing_assessments > 0:
        reasons.append("Confirmed missing coursework")
    if low_exam:
        reasons.append("Estimated final exam below 70%")

    # Check priority students first so they are not counted twice
    if very_low_grade or missing_assignments >= 2:
        category = "Priority Academic Outreach"
    elif low_grade or missing_assessments > 0 or low_exam:
        category = "Follow-Up Recommended"
    else:
        category = "On Track"
        reasons.append("No current academic support flags")

    # The rules can still use grades and missing work without a prediction
    if prediction is None:
        reasons.append("Grade-based only / prediction unavailable")

    return category, reasons


# Recommend academic resources based on the support flags
def get_recommendations(student, grade, prediction, category):
    recommendations = []

    if grade is None:
        return ["Review available grades before making a support classification"]

    # Recommend resources based on each reason for support
    missing = student.get_missing_assessments()
    if missing:
        recommendations.append("Instructor follow-up: " + ", ".join(missing))
    if below_threshold(grade, 75):
        recommendations.append("Tutoring")
    if prediction is not None and below_threshold(prediction, 70):
        recommendations.append("Final exam preparation")
    if category == "Priority Academic Outreach":
        recommendations.append("Academic advising and instructor review")
    if category == "On Track":
        recommendations.append("Routine academic support available")

    return recommendations


# Create simulated message for flagged students
def create_outreach_message(student, grade, prediction, category):
    # Only create messages for priority and follow-up students
    if category not in ("Priority Academic Outreach", "Follow-Up Recommended"):
        return None

    # Start the message with the fictional student ID
    lines = [f"Student ID: {student.student_id}",
             "Subject: Academic support and next steps", "",
             f"Hello {student.student_id},", ""]

    if category == "Priority Academic Outreach":
        lines.append("We would like to connect with you soon to review your academic progress and discuss available support.")
    else:
        lines.append("We wanted to check in on your academic progress and share a few resources that may help.")

    missing = student.get_missing_assessments()
    if missing:
        # Change names like assignment_3 to Assignment 3
        items = [item.replace("_", " ").title() for item in missing]
        lines.append("Please contact your instructor to discuss the following missing coursework: " + ", ".join(items) + ".")

    # Add resources that match the student's academic needs
    if grade is not None and below_threshold(grade, 75):
        lines.append("Tutoring may help you review course material and strengthen your understanding.")

    if prediction is not None and below_threshold(prediction, 70):
        lines.append("We encourage you to use available final exam preparation resources.")

    if category == "Priority Academic Outreach":
        lines.append("Consider meeting with academic advising and your instructor to discuss a plan for the rest of the semester.")

    lines.extend(["", "Please reach out if you would like help connecting with these resources.",
                  "", "Academic Support Team (simulated)"])
    # Join the message lines into one string (nothing is sent)
    return "\n".join(lines)
