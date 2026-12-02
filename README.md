# Student Success and Early Intervention System

CS 3080 Python Final Project | University of Colorado Colorado Springs

## Project Overview

This program analyzes student grades to identify students who may benefit from academic support before the end of the semester. It calculates current grades, estimates final exam scores using historical data, projects final course grades, and recommends resources such as tutoring, academic advising, and instructor follow-up.

All student records are fictional. The program generates simulated outreach messages for review and does not contact students.

## Setup and Running the Program

Python 3, NumPy, and Matplotlib are required. Clone or download this repository and open the project folder in VS Code. Open a terminal in that folder and run:

```powershell
py -m pip install -r requirements.txt
py main.py
```

On systems without the Windows `py` launcher, use `python3` (or `python` if it points to Python 3) in both commands. Run from the folder containing both CSV files.

## Project Files

| File | Purpose |
|---|---|
| `main.py` | Runs the program and coordinates analysis and reporting. |
| `student.py` | Defines the Student class, reads CSV files, validates grades, and calculates current grades. |
| `analysis.py` | Fits the linear regression model and calculates exam estimates, course grade projections, and exam goals. |
| `support.py` | Determines academic support categories, recommends resources, and creates simulated outreach messages. |
| `reporting.py` | Displays the terminal report and saves CSV, text, and chart files. |
| `students.csv` | Contains 15 fictional Fall 2026 student records. |
| `historical_grades.csv` | Contains 75 fictional historical student records from 2021–2025. |
| `requirements.txt` | Lists the required external Python packages. |

## Grade Analysis

The grading structure is based on the CS 3080 course weights:

| Category | Weight |
|---|---:|
| Assignments | 30% |
| Quizzes | 20% |
| Midterm | 15% |
| Semester project | 10% |
| Final exam | 25% |

Assignments, the midterm, project, and final exam are scored out of 100 points. Quizzes are scored out of 5 points. Confirmed missing work (`M`) counts as zero and is flagged. Excused work (`EX`) and pending work (blank) are excluded from current grade calculations. A numeric zero is a grade and is not automatically flagged as missing.

The current grade for this demonstration uses assignments, quizzes, and the midterm. Simple linear regression estimates final exam scores using the weighted pre-final grade as the input and actual historical exam scores as the target. The model is trained on 60 records from 2021–2024 and evaluated on 15 separate records from 2025. Project and final exam outcomes are not included in the model input.

The final course grade projection assumes an 85% project grade if the project is pending. The default target course grade is 70%. Both values are defined in `analysis.py`. Estimates are for planning and are not guaranteed outcomes. If required grade information is unavailable, the program omits the corresponding projection or exam goal.

## Academic Support Categories

| Category | Criteria |
|---|---|
| Priority Academic Outreach | Current grade below 60% or two or more missing assignments. |
| Follow-Up Recommended | Otherwise, current grade below 75%, any confirmed missing coursework, or an available predicted exam score below 70%. |
| On Track | None of the above academic support indicators are present. |
| Insufficient Information | No current grade can be calculated. |

These are demonstration rules, not official university policies. The program can still provide grade-based recommendations when predictions are unavailable.

## Generated Outputs

The program displays a class summary and individual student analysis in the terminal. It also creates the `output/` directory and saves the following files when the required data is available:

- `student_analysis.csv` — student results, support categories, reasons, and recommendations.
- `outreach_messages.txt` — simulated messages for flagged students.
- `historical_trends.png` — historical course and final exam averages by semester.
- `support_summary.png` — student counts by support category.
- `final_exam_regression.png` — historical training and testing data with the fitted regression line.

Generated files are excluded from Git because they can be recreated by running the program. If the program reports a fatal error, do not use old or incomplete output files.

## Demonstration Results

With the included fictional datasets, the program produces the following results:

| Measurement | Result |
|---|---:|
| Current students | 15 |
| Historical students | 75 |
| Current class average | 75.30% |
| Priority Academic Outreach | 3 |
| Follow-Up Recommended | 5 |
| On Track | 7 |
| Insufficient Information | 0 |
| Simulated outreach drafts | 8 |
| Held-out mean absolute error | 6.26 percentage points |

## Limitations

This project is an educational prototype, not a production academic advising system. Predictions are based on synthetic historical data and are less reliable outside the training range. The results do not establish real-world predictive accuracy. Academic indicators are not evidence of personal or mental health concerns. Any actual outreach would require appropriate human review and institutional safeguards.
