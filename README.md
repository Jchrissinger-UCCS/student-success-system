# Student Success and Early Intervention System

CS 3080 Python Final Project - UCCS

I wanted to create a program that could help identify students who may need academic support before the end of the semester. The program uses grades and missing coursework to identify students who may benefit from tutoring, academic advising or instructor follow-up.

I used 15 fictional current students and 75 fictional historical students. The program uses the CS 3080 grading weights to calculate current grades. It also uses linear regression to estimate final exam scores, project final course grades and calculate the exam score needed to reach a 70% course grade. The projection assumes an 85% project grade if the project has not been graded yet.

## How to run

Python, NumPy and Matplotlib are required. Open the project folder in VS Code and run these commands in the terminal:

```
py -m pip install -r requirements.txt
py main.py
```

Use `python3` instead of `py` if needed on your system.

## Python files

- main.py - runs the program
- student.py - loads student data and calculates grades
- analysis.py - handles regression, predictions and exam goals
- support.py - identifies students who may need support and creates outreach messages
- reporting.py - displays results and saves reports and charts

## Results

The program identified 3 students for priority outreach, 5 for follow-up and 7 on track. It saves a student analysis CSV, simulated outreach messages and three charts in the output folder. These files are generated each time the program runs when the required data is available.

All student data is fictional. The predictions are estimates, and the support categories are for this project only. No messages are actually sent. If the program reports a fatal error, do not use the old or incomplete output files.
