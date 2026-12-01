"""
File: view.py
Created by: Lea N, Xander S.
This program defines the user interface for the student information system, including the main window, form fields, and event handlers.

(This is the view. Everything the user sees and interacts with on the front end.)
"""

import tkinter as tk
import customtkinter as ctk
import controller

# We're using dark mode :) very cool
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# To install CustomTkinter on Mac:  /usr/local/bin/python3 -m pip install customtkinter
# To install CustomTkinter on Windows:  py -m pip install customtkinter

# Colors used for the status message
SUCCESS_COLOR = "#3FB950"
NEUTRAL_COLOR = "gray60"


#We installed customtkinter for the modern look and feel of the application, everything else is within the scope of the course. We wanted to make it pretty :)


# Makes the window fade in by turning it a little less see-through every ~20 milliseconds
def fade_in(window, alpha):
    if alpha < 1.0:
        window.attributes("-alpha", alpha)
        window.after(20, fade_in, window, alpha + 0.08)
    else:
        window.attributes("-alpha", 1.0)


# Puts a message in the status bar at the bottom... green if it worked, gray for anything else
def set_status(message, color):
    status_label.configure(text=message, text_color=color)


# Swaps in new text, then locks the box so the user can't type in it (that's illegal)
def show_text(textbox, text):
    textbox.configure(state="normal")
    textbox.delete("1.0", "end")
    textbox.insert("1.0", text)
    textbox.configure(state="disabled")

# When Import CSV is clicked, let the controller do the import and show how it went
def import_clicked():
    message = controller.import_file()
    if message != "":
        set_status(message, SUCCESS_COLOR)


# When Search is clicked, get the matches from the controller and show them
def search_clicked():
    matches = controller.search_student(search_entry.get())

    # Only one student found? Load them into the form so they can be edited
    if len(matches) == 1:
        fill_form(matches[0])
        show_text(results_box, "1 student found. Edit the fields below and click Update.\n\n"
                  + format_record(matches[0]))
    # A bunch of students found? List them all in the results box
    elif len(matches) > 1:
        text = str(len(matches)) + " matches (search by ID to edit one):\n\n"
        for record in matches:
            text = text + format_record(record)
        show_text(results_box, text)


# When Summary Report is clicked, open a second window that fades in and shows the report
def report_clicked():
    report_window = ctk.CTkToplevel(root)
    report_window.title("Summary Report")
    report_window.geometry("520x560")
    report_window.attributes("-alpha", 0.0)

    report_box = ctk.CTkTextbox(report_window, font=APP_FONT, corner_radius=12)
    report_box.pack(fill="both", expand=True, padx=20, pady=20)
    show_text(report_box, controller.get_report())

    # Bring the window to the front (on Windows it can open behind the main one), then fade it in
    report_window.after(150, report_window.lift)
    fade_in(report_window, 0.0)


# Lets you hit Enter in the search box instead of clicking Search
def search_on_enter(event):
    search_clicked()


# Turns one student's info into one neat line for the results box
def format_record(record):
    return (str(record[0]) + "   " + record[1] + " " + record[2] + "   |   " + record[4] + "   |   GPA " + str(record[5]) + "   |   " + record[6] + "\n")


# When Update is clicked, send everything in the form to the controller and show what happened
def update_clicked():
    message = controller.update_record(id_entry.get(), first_entry.get(),last_entry.get(), email_entry.get(), major_entry.get(), gpa_entry.get(), class_entry.get())
    if message == "Student Record Updated Successfully":
        set_status(message, SUCCESS_COLOR)
    elif message != "":
        set_status(message, NEUTRAL_COLOR)


# Wipes the form, then fills each box with the student's info
def fill_form(record):
    clear_form()
    id_entry.insert(0, str(record[0]))
    first_entry.insert(0, str(record[1]))
    last_entry.insert(0, str(record[2]))
    email_entry.insert(0, str(record[3]))
    major_entry.insert(0, str(record[4]))
    gpa_entry.insert(0, str(record[5]))
    class_entry.insert(0, str(record[6]))


# Empties every box in the form
def clear_form():
    id_entry.delete(0, "end")
    first_entry.delete(0, "end")
    last_entry.delete(0, "end")
    email_entry.delete(0, "end")
    major_entry.delete(0, "end")
    gpa_entry.delete(0, "end")
    class_entry.delete(0, "end")


# Shortcut that makes a label and its typing box side by side, so we don't repeat it 7 times
def make_field(label_text, row, column):
    ctk.CTkLabel(form_card, text=label_text, font=APP_FONT).grid(row=row, column=column, padx=(15, 5), pady=8, sticky="e")
    entry = ctk.CTkEntry(form_card, width=230, font=APP_FONT)
    entry.grid(row=row, column=column + 1, padx=(5, 15), pady=8, sticky="w")
    return entry


# Make the main window, give it a title and minimum size, and start it invisible so it can fade in
root = ctk.CTk()
root.title("Student Information System")
root.minsize(760, 720)
root.attributes("-alpha", 0.0)
root.grid_columnconfigure(0, weight=1)

# One font for everything so the whole app matches
APP_FONT = ctk.CTkFont(family="Arial", size=14)

# File menu with Import and Exit (on a Mac it shows up in the top menu bar)
menu_bar = tk.Menu(root)
file_menu = tk.Menu(menu_bar, tearoff=0)
file_menu.add_command(label="Import CSV", command=import_clicked)
file_menu.add_separator()
file_menu.add_command(label="Exit", command=root.quit)
menu_bar.add_cascade(label="File", menu=file_menu)
root.configure(menu=menu_bar)

# The Import CSV button at the top
actions = ctk.CTkFrame(root, fg_color="transparent")
actions.grid(row=1, column=0, padx=25, pady=(20, 10), sticky="ew")

ctk.CTkButton(actions, text="Import CSV", width=150, height=36, command=import_clicked, font=APP_FONT).grid(row=0, column=0, padx=(0, 10))

# Summary report button, right next to Import CSV
ctk.CTkButton(actions, text="Summary Report", width=150, height=36,
              command=report_clicked, font=APP_FONT).grid(row=0, column=1, padx=10)

# The search section: a rounded box holding the search bar and Search button
search_card = ctk.CTkFrame(root, corner_radius=12)
search_card.grid(row=2, column=0, padx=25, pady=10, sticky="ew")
search_card.grid_columnconfigure(0, weight=1)

search_entry = ctk.CTkEntry(search_card, height=36, placeholder_text="Search any field: ID, name, email, major, GPA, classification", font=APP_FONT)
search_entry.grid(row=0, column=0, padx=(15, 10), pady=15, sticky="ew")
search_entry.bind("<Return>", search_on_enter)
ctk.CTkButton(search_card, text="Search", width=110, height=36, command=search_clicked, font=APP_FONT).grid(row=0, column=1, padx=(0, 15), pady=15)

# The scrollable box where search results show up
results_box = ctk.CTkTextbox(search_card, height=150, corner_radius=8,font=APP_FONT)
results_box.grid(row=1, column=0, columnspan=2, padx=15, pady=(0, 15), sticky="ew")
show_text(results_box, "Search results will appear here.")

# The Student Details section, we're making a rounded box with a title
form_card = ctk.CTkFrame(root, corner_radius=12)
form_card.grid(row=3, column=0, padx=25, pady=10, sticky="ew")

ctk.CTkLabel(form_card, text="Student Details", font=APP_FONT).grid(row=0, column=0, columnspan=4, padx=15, pady=(12, 4), sticky="w")

# The 7 form boxes, laid out in two columns
id_entry = make_field("Student ID", 1, 0)
first_entry = make_field("First Name", 1, 2)
last_entry = make_field("Last Name", 2, 0)
email_entry = make_field("Email", 2, 2)
major_entry = make_field("Major", 3, 0)
gpa_entry = make_field("GPA", 3, 2)
class_entry = make_field("Classification", 4, 0)

# The green Update button and gray Clear button under the form
form_buttons = ctk.CTkFrame(form_card, fg_color="transparent")
form_buttons.grid(row=5, column=0, columnspan=4, pady=(8, 15))
ctk.CTkButton(form_buttons, text="Update Student", width=150, height=36, fg_color="#2E7D32", hover_color="#1B5E20", command=update_clicked, font=APP_FONT).grid(row=0, column=0, padx=10)
ctk.CTkButton(form_buttons, text="Clear", width=110, height=36, fg_color="gray35", hover_color="gray25",command=clear_form, font=APP_FONT).grid(row=0, column=1, padx=10)

# The status message at the bottom of the window
status_label = ctk.CTkLabel(root, text="Click Import CSV to load student data.", text_color=NEUTRAL_COLOR, font=APP_FONT)
status_label.grid(row=4, column=0, padx=25, pady=(5, 15), sticky="w")
