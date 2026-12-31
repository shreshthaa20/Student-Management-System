class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age


class Student(Person):
    def __init__(self, student_id, name, age, course, marks):
        super().__init__(name, age)
        self.student_id = student_id
        self.course = course
        self.marks = marks

    def display_details(self):
        print("\n--- Student Details ---")
        print(f"Student ID : {self.student_id}")
        print(f"Name       : {self.name}")
        print(f"Age        : {self.age}")
        print(f"Course     : {self.course}")
        print(f"Marks      : {self.marks}")

    def update_details(self, name, age, course, marks):
        self.name = name
        self.age = age
        self.course = course
        self.marks = marks

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "name": self.name,
            "age": self.age,
            "course": self.course,
            "marks": self.marks,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            int(data["student_id"]),
            str(data["name"]),
            int(data["age"]),
            str(data["course"]),
            float(data["marks"]),
        )


class Teacher(Person):
    def __init__(self, teacher_id, name, age, subject):
        super().__init__(name, age)
        self.teacher_id = teacher_id
        self.subject = subject

    def display_details(self):
        print("\n--- Teacher Details ---")
        print(f"Teacher ID : {self.teacher_id}")
        print(f"Name       : {self.name}")
        print(f"Age        : {self.age}")
        print(f"Subject    : {self.subject}")
