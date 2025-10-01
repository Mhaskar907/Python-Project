from tkinter import *
import mysql.connector

def submitact():
    user = u1.get()
    passw = p1.get()
    logintodb(user, passw)

def logintodb(user, passw):
    try:
        con = mysql.connector.connect(
            host="localhost",     # Fixed typo here
            user="root",
            password="",
            database="college"
        )
        cursor = con.cursor()
        cursor.execute("SELECT * FROM login")
        myresult = cursor.fetchall()
        status = False

        for x in myresult:
            if x[0] == user and x[1] == passw:
                status = True
                break

        if status:
            print("Login successful")
        else:
            print("Bad credentials")

        con.close()

    except Exception as e:
        print("Error occurred:", e)

root = Tk()  # Fixed here
root.geometry("300x300")  # Fixed geometry string
root.title("Login Page")

l1 = Label(root, text="Username")
l1.place(x=50, y=20)

u1 = Entry(root, width=35)
u1.place(x=150, y=20, width=100)

l2 = Label(root, text="Password")
l2.place(x=50, y=50)

p1 = Entry(root, show="*", width=35)
p1.place(x=150, y=50, width=100)

submit = Button(root, text="Login", bg="blue", fg="white", command=submitact)
submit.place(x=150, y=135, width=55)

root.mainloop()
