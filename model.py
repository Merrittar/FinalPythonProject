""" File: model.py
Created by: Lea N, Xander S.
This program defines the Student class, handles data validation, and manages the SQLite database for student records.

(This one handles all of the data on the back-end, the user doesn't really see any of this. )

"""


import os
import sqlite3

#find the folder this program is saved in, and put the student.db into the same folder.
file_path = os.path.normcase(__file__) 
#slides: figuring this out between mac and windows was pretty difficult. 
# We have to cut the filename off of the folder so that it works on mac and windows...


parts = file_path.split(os.sep)
folder = os.sep.join(parts[0:len(parts) - 1])
database_path = os.path.join(folder, "students.db")
log_path = os.path.join(folder, "rejected_records.txt")

valid_majors = ["CIS", "Accounting", "Finance", "Management", "Marketing", "Computer Science", "Economics", "Supply Chain"]

valid_student_classifications = ["Freshman", "Sophomore", "Junior", "Senior", "Graduate"]


# This holds the data for one student record
class Student:
    def __init__(self, student_id, first_name, last_name, email,
                 major, gpa, classification):
        self.student_id = student_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.major = major
        self.gpa = gpa
        self.classification = classification


# Cleans one record, then checks it for any problems
# Returns a list holding the Student and a list of errors (empty list = valid)
def clean_n_validate(student_id, first_name, last_name, email, major, gpa_text, classification):
    # Cleaning: strip() removes extra spaces from the beginning and end of each value
    student_id = student_id.strip()
    first_name = first_name.strip()
    last_name = last_name.strip()
    email = email.strip()
    major = major.strip()
    gpa_text = gpa_text.strip()
    classification = classification.strip()

    # Fix the capital letters of the classification by matching it to the valid list
    # (upper() lets "junior" or "JUNIOR" match "Junior")
    for valid in valid_student_classifications:
        if classification.upper() == valid.upper():
            classification = valid

    # time to validate... every problem found is added to the errors list
    errors = []

    if not student_id.isdigit():
        errors.append("Student ID must be numeric")

    if first_name == "":
        errors.append("Missing first name")

    if last_name == "":
        errors.append("Missing last name")

    if email == "":
        errors.append("Missing email")
    elif not email.upper().endswith("@APPSTATE.EDU"):
        errors.append("Email must end with @appstate.edu")
    elif first_name != "" and last_name != "":
        # The email must start with first.last; slicing takes that many characters from the start
        # (upper() makes the check ignore capital letters)
        expected_email = (first_name + "." + last_name).upper()
        if email.upper()[0:len(expected_email)] != expected_email:
            errors.append("Email does not match student name")

    if major == "":
        errors.append("Missing major")
    elif not major in valid_majors:
        errors.append("Invalid major: " + major)

    gpa = 0.0
    if gpa_text == "":
        errors.append("Missing GPA")
    else:
        try:
            gpa = float(gpa_text)
            if gpa < 0.0 or gpa > 4.0:
                errors.append("GPA must be between 0.0 and 4.0")
        except ValueError:
            errors.append("GPA must be numeric")

    if classification == "":
        errors.append("Missing classification")
    elif not classification in valid_student_classifications:
        errors.append("Invalid classification: " + classification)

    student = Student(student_id, first_name, last_name, email,
                      major, gpa, classification)
    return [student, errors]


# Creates the students table :D conn creates the database if it doesn't exist
def create_table():
    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY,
            first_name TEXT, last_name TEXT, email TEXT, major TEXT, gpa REAL,
            classification TEXT) """)
    conn.commit()
    conn.close()


# Removing old records so that a new import starts us fresh, delete the old database file if there's one already there 
def clear_students():
    if os.path.exists(database_path):
        os.remove(database_path)
    create_table()


# Adds one student to the database using ? placeholders
def add_student(student):
    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO students(
            student_id, first_name, last_name, email, major, gpa, classification)
            VALUES(?, ?, ?, ?, ?, ?, ?) """, (int(student.student_id), student.first_name, student.last_name,
              student.email, student.major, student.gpa, student.classification))
    conn.commit()
    conn.close()


# Returns one record (a tuple), or None if not found
# slides: The whole sql part was pretty easy because we have both taken database with Dr. Bao 
def get_student(student_id):
    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
    results = cursor.fetchall()
    conn.close()
    if len(results) == 0:
        return None
    return results[0]


# Returns every record in the database as a list of tuples
def get_all_students():
    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    results = cursor.fetchall()
    conn.close()
    return results


# Saves changes to one student when they're updated in the database
def update_student(student):
    conn = sqlite3.connect(database_path)
    cursor = conn.cursor()
    cursor.execute("""UPDATE students
        SET first_name = ?, 
        last_name = ?, 
        email = ?,
        major = ?, 
        gpa = ?, 
        classification = ?
        WHERE student_id = ?""", 
        (student.first_name, student.last_name, student.email,
              student.major, student.gpa, student.classification,
              int(student.student_id)))
    conn.commit()
    conn.close()


# Reads the CSV file, validates every record, and stores the valid ones
# Returns a list holding the number of valid records and a list of rejected messages
def load_csv(filename):
    file = open(filename, "r")
    # reading the first line the header row so the loop below skips it
    header = file.readline()
    lines = []
    for line in file:
        lines.append(line)
    file.close()

    # Collect every Student ID first so we can find duplicates
    all_ids = []
    for line in lines:
        fields = line.strip().split(",")
        all_ids.append(fields[0].strip())

    clear_students()
    valid_count = 0
    rejected = []
    # Row 1 is the header
    row_number = 1

    for line in lines:
        row_number = row_number + 1

        # We're only processing the lines that aren't missing content
        if line.strip() != "":
            fields = line.strip().split(",")
            if len(fields) != 7:
                rejected.append("Row " + str(row_number) + ": wrong number of fields")
            else:
                result = clean_n_validate(fields[0], fields[1], fields[2], fields[3], fields[4], fields[5], fields[6])
                student = result[0]
                errors = result[1]

                # Two records with the same ID: we can't tell which is correct
                if all_ids.count(student.student_id) > 1:
                    errors.append("Duplicate Student ID")

                if len(errors) == 0:
                    add_student(student)
                    valid_count = valid_count + 1
                else:
                    rejected.append("Row " + str(row_number) + " (ID " + student.student_id + "): " + "; ".join(errors))

    return [valid_count, rejected]


# Saving the rejected records 
def save_rejected_log(rejected):
    file = open(log_path, "w")
    for message in rejected:
        file.write(message + "\n")
    file.close()
