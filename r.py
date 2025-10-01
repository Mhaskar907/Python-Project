from tkinter.ttk import *
from tkinter import *
import mysql.connector
from tkinter import messagebox

# Connect to database
mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="college"
)
mycursor = mydb.cursor()

# Main window
root = Tk()
root.title("Student Data")
root.geometry("500x250")

# Labels
Label(root, text="Roll No", width=20, height=2, bg="pink").grid(row=0, column=0)
Label(root, text="Name", width=20, height=2, bg="pink").grid(row=1, column=0)
Label(root, text="Semester", width=20, height=2, bg="pink").grid(row=2, column=0)
Label(root, text="City", width=20, height=2, bg="pink").grid(row=3, column=0)

# Entry fields
e1 = Entry(root, width=30, borderwidth=8)
e1.grid(row=0, column=1)
e2 = Entry(root, width=30, borderwidth=8)
e2.grid(row=1, column=1)
e3 = Entry(root, width=30, borderwidth=8)
e3.grid(row=2, column=1)
e4 = Entry(root, width=30, borderwidth=8)
e4.grid(row=3, column=1)

# Functions
def Register():
    Id = e1.get()
    Name = e2.get()
    Sem = e3.get()
    City = e4.get()
    
    if (Id != "" and Name != "" and Sem != "" and City != ""):
        Insert = "INSERT INTO student(id, name, sem, city) VALUES (%s, %s, %s, %s)"
        Value = (Id, Name, Sem, City)
        try:
            mycursor.execute(Insert, Value)
            mydb.commit()
            messagebox.showinfo("Information", "Record inserted successfully!")
            Clear()
        except:
            messagebox.showerror("Error", "Failed to insert record into database.")
    else:
        if (Id == "" and Name == "" and Sem == "" and City == ""):
            messagebox.showwarning("Warning", "Please fill all the details!")
        else:
            messagebox.showwarning("Warning", "Some fields are left blank!")

def Clear():
    e1.delete(0, END)
    e2.delete(0, END)
    e3.delete(0, END)
    e4.delete(0, END)

# Buttons
Button(root, text="Register", width=10, height=2, command=Register).grid(row=7, column=0)
Button(root, text="Clear", width=10, height=2, command=Clear).grid(row=7, column=1)

# Main loop
root.mainloop()
