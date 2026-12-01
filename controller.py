"""File: Controller.py
Created by: Lea N, Xander S.
This program handles the user interface and interactions for the student information system, including importing, searching, and updating student records.

(This is the controller file, like the middleman between what the user sees and the data; view and model.)
"""

import model
from tkinter import messagebox
from tkinter import filedialog


# Lets the user grab the CSV and import it
def import_file():
    # returning the filepath for user
    filename = filedialog.askopenfilename()
    if filename == "":
        return ""

    answer = messagebox.askyesno("Import Data", "This will replace all current records. Continue?")
    if not answer:
        return ""

    # return the list of both the valid and rejected records
    result = model.load_csv(filename)
    valid_count = result[0]
    rejected = result[1]
    rejected_count = len(rejected)
    model.save_rejected_log(rejected)

# Pop up a box reporting how many students got saved and how many got tossed, then send a little summary back to show at the bottom of the window
    messagebox.showinfo("Import Complete", f"Valid records saved: {valid_count}\nRecords rejected: {rejected_count}\n\nReasons saved to rejected_records.txt")
    return f"Imported {valid_count} records. Rejected {rejected_count} records."


# Searching every field of all students and returning a list of the records that match
def search_student(search_text):
    # using upper() to ignore the caps
    search_text = search_text.strip().upper()
    if search_text == "":
        messagebox.showerror("Search Error", "Enter something to search for.")
        return []

    # Check every field of every student and add the student once if any field matches
    matches = []
    for record in model.get_all_students():
        found = False
        for value in record:
            if str(value).upper() == search_text:
                found = True
        if found:
            matches.append(record)

    if len(matches) == 0:
        messagebox.showerror("Search Error", "No students match that search.")
    return matches


# Validates the form values and saves them; returns a status message ("" if nothing was saved)
def update_record(student_id, first_name, last_name, email, major, gpa, classification):
    # Same validation as the import, so bad data can't get in here either
    # clean_n_validate returns a list of the student and list of errors
    result = model.clean_n_validate(student_id, first_name, last_name, email, major, gpa, classification)
    student = result[0]
    errors = result[1]
    if len(errors) > 0:
        messagebox.showerror("Input Error", "\n".join(errors))
        return ""

    if model.get_student(int(student.student_id)) == None:
        messagebox.showerror("Update Error", "Unable to locate student record.")
        return ""

    answer = messagebox.askyesno("Update Student", "Save changes to this student?")
    if answer:
        model.update_student(student)
        messagebox.showinfo("Success", "Student record updated successfully.")
        return "Student Record Updated Successfully"
    return "Update Cancelled"

def get_report():
    return model.build_report()
