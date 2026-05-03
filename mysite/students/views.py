from django.views.generic import ListView, CreateView, View, TemplateView
from .models import Student, Teacher, Course
from django.urls import reverse_lazy
from .forms import StudentForm
from django.db.models import Q, Count, Avg

from django.http import HttpResponse
from faker import Faker
import random
import json

fake = Faker()

class LoadTestDataView(View):
    def get(self, request, *args, **kwargs):
        teachers = []
        for _ in range(3):
            teacher = Teacher.objects.create(
                name=fake.name(),
                experience_years=random.randint(1, 20)
            )
            teachers.append(teacher)

        courses_data = [
            {"title": "Python", "difficulty": 3},
            {"title": "Django", "difficulty": 4},
            {"title": "AI", "difficulty": 5},
            {"title": "Data Science", "difficulty": 5},
        ]

        courses = [Course.objects.create(**c) for c in courses_data]

        students = []
        for _ in range(12):
            student = Student.objects.create(
                name=fake.first_name(),
                age=random.randint(18, 25),
                score=random.randint(70, 100),
                hours_studied=random.randint(1, 24),
                teacher=random.choice(teachers)
            )

            student_courses = random.sample(courses, k=random.randint(1, 3))
            student.courses.set(student_courses)
            students.append(student)

        return HttpResponse(f"Created {len(teachers)} teachers, "
                                f"{len(courses)} courses,"
                                f"{len(students)} students"
                            )

class StudentListView(ListView):
    model = Student
    template_name = "list.html"
    context_object_name = "students"

    def get_queryset(self):
        return Student.objects.select_related(
            "teacher"
        ).prefetch_related(
            "courses"
        ).filter(
            score__gt=80
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["top3"] = Student.objects.order_by("-score")[:3]
        context["q_filtered"] = Student.objects.filter(
            Q(score__gt=90) | Q(hours_studied__gt=5)
        )

        return context

class StudentCreateView(CreateView):
    model = Student
    form_class = StudentForm
    template_name = "add.html"
    success_url = reverse_lazy("student_list")

class TeacherListView(ListView):
    model = Teacher
    template_name = "teachers.html"
    context_object_name = "teachers"

    def get_queryset(self):
        return Teacher.objects.annotate(
            avg_score=Avg("students__score")
        )

class CourseListView(ListView):
    model = Course
    template_name = "courses.html"
    context_object_name = "courses"

    def get_queryset(self):
        return Course.objects.annotate(students_count=Count("students")).filter(
            students_count__gt = 2
        )

class DashboardView(TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        stats = Student.objects.aggregate(
            total_students=Count("id"),
            avg_score=Avg("score")
        )

        context["total_students"] = stats["total_students"]
        context["avg_score"] = round(stats["avg_score"] or 0, 2)
        context["total_courses"] = Course.objects.count()
        context["total_teachers"] = Teacher.objects.count()

        courses = Course.objects.annotate(
            student_count=Count("students")
        )

        course_labels = [c.title for c in courses]
        course_data = [c.student_count for c in courses]

        context["courses_labels"] = json.dumps(course_labels)
        context["courses_data"] = json.dumps(course_data)

        return context




