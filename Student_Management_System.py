import mysql.connector
import csv
from mysql.connector import Error

# Connecting To Mysql server

class Student_Management_System:
     
    
    def __init__(self):
        '''Initializes the system and connect to mysql server.'''

        try:
            #connecting to mysql server
            self.connect = mysql.connector.connect(
                host = 'localhost',
                user = 'root',
                password = 'root'
            )
        
            # creating cursor object to execute sql queries
            self.cursor = self.connect.cursor()
            print('Connected to MySQL Successfully!')

            # calling databse setup method
            self.create_database()
            self.create_table()
            self.permissions = {
                "admin":["add","view","update","delete","search","export"],
                "teacher":["add","view","update","search"],
                "viewer":["view","search"]
            }
            
            # Action mapping goes here
            self.actions = {
                "1":("add",self.add_student),
                "2":("view",self.view_students),
                "3":("update",self.update_student),
                "4":("delete",self.delete_student),
                "5":("search",self.search_student),
                "6":("export",self.export_to_csv),
                "0":("exit",None)
            }
        except Error as e:
            print("Connection Error:",e)


    def create_database(self):
        ''' Creating student_db database if it does not already exits.'''

        self.cursor.execute('Create database if not exists student_bd')
        print("Database ready!")
    

    def create_table(self):

        # Select Database
        self.cursor.execute("USE student_bd")
        

        # SQL query to create table
        create_table_query = """
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(50) NOT NULL,
                age INT,
                course VARCHAR(50),
                marks FLOAT
                )"""
        
        # Execute query
        self.cursor.execute(create_table_query)

        print("Students table ready")


    def add_student(self):
        ''' Insert a new student record into the table.'''


        try:
            name = input("Enter Name: ")
            age = int(input("Enter Age: "))
            course = input("Enter Course: ")
            marks = float(input("Enter Marks (0-100): "))

            # Validate name
            if not name:
                print("Name cannot be empty.")
                return
            # Validate marks
            if not marks.isdigit():
                return
            if marks < 0 or marks >100:
                print('Marks must be between 0 and 100.')
                return

            query = """
                INSERT INTO  students (name,age,course,marks) VALUES (%s,%s,%s,%s)"""
            
            values = (name,age,course,marks)

            self.cursor.execute(query,values)

            self.connect.commit()

            print("\n Student added successfully!!")
        
        except Error as e:
            self.connect.rollback()
            print("Error: ",e)


    def view_students(self):
        ''' Displays all student records from the table.'''

        try:
            self.cursor.execute("SELECT * FROM students")

            rows = self.cursor.fetchall()
            if rows:
                print("\n======Student List======")
                print("-"*45)
                print(f"{'ID':<5} {'Name':<20} {'Marks':<10}")
                print("-"*45)

                for row in rows:
                    print(f"{row[0]:<5} {row[1]:<20} {row[2]:<10}")

                    print("-"*45)
            else:
                print("No students found.")

        except Error as e:
            print("Error: ",e)


    def update_student(self):
        ''' Updates marks of a student using student ID.'''

        try:
            student_id = int(input("Enter Student ID to update: "))
            new_marks = float(input("Enter New Marks: "))

            query = "UPDATE students SET marks = %s WHERE id = %s"
            self.cursor.execute(query,(new_marks,student_id))
            self.connect.commit()

            print("Student Marks update successfully!!")
        
        except Error as e:
            self.connect.rollback()
            print("Error: ",e)
    

    def delete_student(self):
        ''' Deletes a student record using student ID.'''

        try:
            student_id_input = input("Enter Student ID to delete: ")

            if not student_id_input.isdigit():
                print("Invalid ID. Please enter a number.")
                return
            student_id = int(student_id_input)

            self.cursor.execute("SELECT * FROM students WHERE  id = %s", (student_id,))
            record = self.cursor.fetchone()
            if not record:
                print("Student not found")
                return
            
            print(f"\n Student Found: ID={record[0]},Name={record[1]},Marks={record[2]}")

            confirm = input("Are you sure you want to delete this student?(yes/no): ").lower()

            if confirm =="yes":
                query = "DELETE FROM students WHERE id = %s"
                self.cursor.execute(query,(student_id,))
                self.connect.commit()
                print("\nStudent deleted successfully!!")
            else:
                print("\nDeletion cancelled.")

        except Error as e:
            self.connect.rollback()
            print("Error: ",e)
    

    def search_student(self):
        '''Search student by name using Like operator.'''

        try:
            name = input("Enter student name to search: ")

            query = "Select * FROM students WHERE  name like %s"
            self.cursor.execute(query,(f"%{name}%",))

            records = self.cursor.fetchall()
            
            if records:
                for row in records:
                    print(row)
            else:
                print("NO student found.")

        except Error as e:
            print("Error: ",e)
    

    def show_top_scorer(self):
        ''' Displays the student with highest marks.'''

        try:
            query = "Select * FROM students ORDER BY marks DESC LIMIT 3"
            self.cursor.execute(query)

            records = self.cursor.fetchall()
            if records:
                for row in records:
                    print(row)
            else:
                print("NO Record found")
        
        except Error as e:
            print("Error as: ",e)


    def show_average_marks(self):
        ''' Calculating and display the average marks of all students.'''

        try:
            query = "SELECT AVG(marks) FROM students"
            self.cursor.execute(query)
            
            result = self.cursor.fetchone()

            if result[0] is not None:
                print(f"\nAverage Marks: {round(result[0],2)}")
            else:
                print("No records found to calculate average.")

        except Error as e:
            print("Error: ",e)
    

    def show_students_with_grade(self):
        ''' Displays all the students along with calculated grade using SQL CASE.''' 

        try:
            query = """
                SELECT id,name,marks,
                CASE
                    WHEN marks >= 90 THEN 'A'
                    WHEN marks >= 75 THEN 'B'
                    WHEN marks >= 90 THEN 'C'
                    ElSE 'fail'
                    END AS GRADE
                    FROM students
                    """
            self.cursor.execute(query)
            records = self.cursor.fetchall()

            if records:
                print("\nStudent Grades: ")
                print("----------------------------")
                for row in records:
                    print(f"ID: {row[0]} | Name: {row[1]} | Marks: {row[2]} | Grade: {row[3]}")
            else:
                print("No records found.")
            
        except Error as e:
            print("Error: ",e)

    def export_to_csv(self):
        ''' Export all student record to CSV file.'''

        try:
            self.cursor.execute("SELECT * FROM students")
            records = self.cursor.fetchall()

            if not records:
                print("No records to export.")
                return
            
            with open("students.csv",mode='w',newline="") as file:
                writer = csv.writer(file)

                # Write Header
                writer.writerow(["ID","Name","Marks"])
                # Write data rows
                writer.writerows(records)
            
            print("Data exported successfully to students.csv")
        
        except Exception as e:
            print("Error: ",e)

            
    def close_connection(self):
        ''' Closes database cursor and connection safely.'''

        if self.cursor:
            self.cursor.close()
        if self.connect:
            self.connect.close()

        print("Database connection closed.")

    
    def Menu(self):

        while True:
            print("\n===== STUDENT MANAGEMENT SYSTEM =====")

            for key,(action_name,_) in self.actions.items():
                if action_name == "exit":
                    print(f"{key}.Exit")
                elif action_name in self.permissions[self.role]:
                    print(f"{key}.{action_name.capitalize()} Student")
             
            choice = input("\nEnter your choice: ")
            
            if choice in self.actions:
                action_name,action_function = self.actions[choice]

                if action_name == "exit":
                    print("Exiting....")
                    break

                if action_name in self.permissions[self.role]:
                    action_function()
                else:
                    print("Access Denied!!")
            else:
                print("Invalid Choice!")

    def login(self):
        ''' Admin Login System'''

        attempts = 3
        while attempts>0:
            username = input("Enter Username: ")
            password = input("Enter Password: ")

            query = "SELECT * FROM users WHERE username = %s AND password = %s"
            self.cursor.execute(query,(username,password))
            result = self.cursor.fetchone()

            if result:
                self.role = result[3] # stores role
                print(f"\nLogin Successfully!! Role: {self.role}\n")
                return True
            else:
                attempts -=1
                print(f"Invalid credentials! Attempts Left: {attempts}")
        
        print("Too many failed attempts. Access"
        "")
        return False


# Run Program

if __name__=='__main__':
    system=Student_Management_System()
    try:
        if system.login():
            system.Menu()
        else:
            print("Exiting Program")
    finally:
        system.close_connection()
        print('dlkjflk')

        print('dgkjakljkfjlkjaf')
        print('dkjfdkl')