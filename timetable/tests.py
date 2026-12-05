from datetime import time
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from academics.models import Department, Course, Subject
from teachers.models import Teacher
from timetable.models import TimetableSlot

User = get_user_model()

class TimetableSystemTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.dept = Department.objects.create(code="ME", name="Mechanical Engineering")
        self.course = Course.objects.create(code="BTECH-ME", name="B.Tech ME", department=self.dept)
        
        self.user = User.objects.create_user(
            username="prof_sg",
            password="password123",
            role="TEACHER",
            first_name="Subhasis",
            last_name="Ghosh"
        )
        self.teacher = Teacher.objects.create(
            user=self.user,
            teacher_id="TCH_ME_SG",
            department=self.dept,
            designation="Assistant Professor"
        )
        self.subject = Subject.objects.create(
            code="ES-ME301",
            name="Engineering Mechanics",
            department=self.dept,
            course=self.course,
            semester=3,
            credits=4.0,
            subject_type="Theory",
            teacher=self.teacher
        )
        self.slot = TimetableSlot.objects.create(
            department=self.dept,
            course=self.course,
            semester=3,
            day="Monday",
            start_time=time(9, 30),
            end_time=time(10, 25),
            subject=self.subject,
            teacher=self.teacher,
            room_number="LH-225"
        )

    def test_timetable_slot_creation(self):
        """Timetable slot is correctly saved and string representation contains day, time, code, and room."""
        self.assertEqual(TimetableSlot.objects.count(), 1)
        self.assertEqual(self.slot.room_number, "LH-225")
        self.assertIn("ES-ME301", str(self.slot))
        self.assertIn("LH-225", str(self.slot))

    def test_view_timetable_authenticated(self):
        """Authenticated users can access the weekly timetable view."""
        self.client.login(username="prof_sg", password="password123")
        response = self.client.get(reverse('timetable:view_timetable'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('timetable_by_day', response.context)
        self.assertEqual(len(response.context['timetable_by_day']['Monday']), 1)
