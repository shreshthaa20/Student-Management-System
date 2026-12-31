import csv
import json
import os
from datetime import datetime

from decorators import admin_required, log_operation, max_attempts, measure_time
from student import Student, Teacher


class StudentAlreadyExistsError(Exception):
    pass


class StudentNotFoundError(Exception):
    pass


class InvalidStudentDataError(Exception):
    pass


class StudentManager:
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"

    def __init__(self, file_name="students.json"):
        self.students = []
        self.is_admin = False
        self.data_is_valid = True
        self.file_name = file_name
        self.load_students()

    def get_integer(self, prompt, minimum=None):
        while True:
            try:
                val = int(input(prompt))
                if minimum is not None and val < minimum:
                    print(f"Value must be at least {minimum}.")
                    continue
                return val
            except ValueError:
                print("Please enter a valid integer.")

    def get_marks(self, prompt="Enter Marks: "):
        while True:
            try:
                marks = float(input(prompt))
                if marks < 0 or marks > 100:
                    raise ValueError("Marks must be between 0 and 100.")
                return marks
            except ValueError as e:
                print("Invalid marks:", e)

    def get_text(self, prompt):
        while True:
            text = input(prompt).strip()
            if text:
                return text
            print("This field cannot be empty.")

    def load_students(self):
        if not os.path.exists(self.file_name):
            self.students = []
            return

        try:
            with open(self.file_name, "r") as f:
                data = json.load(f)

            if not isinstance(data, list):
                raise InvalidStudentDataError("JSON must contain a list of students.")

            loaded = []
            seen_ids = set()

            for item in data:
                if not isinstance(item, dict):
                    raise InvalidStudentDataError("Invalid student record.")

                s = Student.from_dict(item)
                if s.student_id <= 0 or s.age <= 0 or not (0 <= s.marks <= 100):
                    raise InvalidStudentDataError("Invalid field values in JSON.")
                if s.student_id in seen_ids:
                    raise InvalidStudentDataError("Duplicate Student ID in JSON.")

                seen_ids.add(s.student_id)
                loaded.append(s)

            self.students = loaded
            print("Student records loaded successfully.")
        except (json.JSONDecodeError, OSError, KeyError, TypeError, ValueError) as e:
            self.data_is_valid = False
            print("Unable to load student records:", e)
        except InvalidStudentDataError as e:
            self.data_is_valid = False
            print("Invalid student data:", e)

    def save_students(self):
        # Don't overwrite the file if loading it failed earlier
        if not self.data_is_valid:
            print("Saving disabled because the existing JSON data could not be loaded safely.")
            return False

        try:
            with open(self.file_name, "w") as f:
                json.dump([s.to_dict() for s in self.students], f, indent=4)
            return True
        except OSError as e:
            print("File saving error:", e)
            return False

    def find_student(self, student_id):
        for s in self.students:
            if s.student_id == student_id:
                return s
        raise StudentNotFoundError("Student ID does not exist.")

    def record_login(self, status, username):
        try:
            with open("login_history.log", "a") as f:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"{now} - {username} - {status}\n")
        except OSError as e:
            print("Login history error:", e)

    @log_operation
    @max_attempts(3)
    @measure_time
    def admin_login(self):
        if self.is_admin:
            print("Admin is already logged in.")
            return True

        username = input("Enter username: ")
        password = input("Enter password: ")

        if username == self.ADMIN_USERNAME and password == self.ADMIN_PASSWORD:
            self.is_admin = True
            print("Admin login successful!")
            self.record_login("SUCCESS", username)
            return True

        print("Invalid username or password.")
        self.record_login("FAILED", username)
        return False

    @log_operation
    @admin_required
    @measure_time
    def add_student(self):
        try:
            student_id = self.get_integer("Enter Student ID: ", minimum=1)
            if any(s.student_id == student_id for s in self.students):
                raise StudentAlreadyExistsError("This Student ID already exists.")

            name = self.get_text("Enter Name: ")
            age = self.get_integer("Enter Age: ", minimum=1)
            course = self.get_text("Enter Course: ")
            marks = self.get_marks()

            student = Student(student_id, name, age, course, marks)
            self.students.append(student)

            if self.save_students():
                print("Student added successfully!")
            else:
                self.students.remove(student)
                print("Student could not be saved.")
        except StudentAlreadyExistsError as e:
            print(e)

    @log_operation
    @measure_time
    def view_students(self):
        if not self.students:
            print("No student records found.")
            return
        for s in self.students:
            s.display_details()

    @log_operation
    @measure_time
    def search_student(self):
        student_id = self.get_integer("Enter Student ID to search: ", minimum=1)
        try:
            self.find_student(student_id).display_details()
        except StudentNotFoundError as e:
            print(e)

    @log_operation
    @admin_required
    @measure_time
    def update_student(self):
        student_id = self.get_integer("Enter Student ID to update: ", minimum=1)
        try:
            s = self.find_student(student_id)
            print("Press Enter to keep the current value.")

            name = input(f"Enter Name [{s.name}]: ").strip() or s.name
            age_str = input(f"Enter Age [{s.age}]: ").strip()
            course = input(f"Enter Course [{s.course}]: ").strip() or s.course
            marks_str = input(f"Enter Marks [{s.marks}]: ").strip()

            age = s.age
            if age_str:
                age = int(age_str)
                if age <= 0:
                    raise ValueError("Age must be positive.")

            marks = s.marks
            if marks_str:
                marks = float(marks_str)
                if not 0 <= marks <= 100:
                    raise ValueError("Marks must be between 0 and 100.")

            old = (s.name, s.age, s.course, s.marks)
            s.update_details(name, age, course, marks)

            if self.save_students():
                print("Student updated successfully!")
            else:
                s.update_details(*old)
                print("Update was not saved.")
        except StudentNotFoundError as e:
            print(e)
        except ValueError as e:
            print("Invalid input:", e)

    @log_operation
    @admin_required
    @measure_time
    def delete_student(self):
        student_id = self.get_integer("Enter Student ID to delete: ", minimum=1)
        try:
            s = self.find_student(student_id)
            confirm = input(f"Delete {s.name}? (yes/no): ").strip().lower()
            if confirm != "yes":
                print("Deletion cancelled.")
                return

            self.students.remove(s)
            if self.save_students():
                print("Student deleted successfully!")
            else:
                self.students.append(s)
                print("Deletion was not saved.")
        except StudentNotFoundError as e:
            print(e)

    @log_operation
    @measure_time
    def calculate_average(self):
        if not self.students:
            print("No student records available.")
            return
        avg = sum(s.marks for s in self.students) / len(self.students)
        print(f"Average Marks: {avg:.2f}")

    @log_operation
    @admin_required
    @measure_time
    def export_csv(self):
        fields = ["student_id", "name", "age", "course", "marks"]
        try:
            with open("students.csv", "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                for s in self.students:
                    writer.writerow(s.to_dict())
            print("Student records exported to students.csv!")
        except OSError as e:
            print("CSV export error:", e)

    @log_operation
    @measure_time
    def view_teacher_demo(self):
        teacher = Teacher(101, "Dr. Sharma", 42, "Computer Science")
        teacher.display_details()
