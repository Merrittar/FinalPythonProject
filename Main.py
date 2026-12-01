"""File: main.py
Created by: Lea N, Xander S.
This program serves as the entry point for the student information system, initializing the database and launching the user interface.

(This is the Main file. This will combine everything and run it so we can see our application window)
"""


import model
import view


# main creates the database table if needed and runs the program 
def main():
    model.create_table()
    view.fade_in(view.root, 0.0)
    view.root.mainloop()


if __name__ == "__main__":
    main()
