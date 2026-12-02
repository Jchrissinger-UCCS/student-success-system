'''
Student Success and Early Intervention System
CS 3080 Python Final Project
'''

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


# Test for student class
if __name__ == "__main__":
    grades = {
        "assignment_1": 85,
        "assignment_2": 75,
        "assignment_3": "M"
    }

    student = Student("StudentFa26_15", 2026, "Fall", "pre_final", grades)

    print("Student Class Test")
    print(student)
    print("Assignment 1:", student.grades["assignment_1"])
    print("Assignment 3:", student.grades["assignment_3"])
