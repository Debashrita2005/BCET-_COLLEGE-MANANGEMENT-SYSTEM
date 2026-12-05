from decimal import Decimal
from django.test import TestCase
from django.db import IntegrityError
from academics.models import Department, Course, Subject

class AcademicsCurriculumModelTests(TestCase):
    def setUp(self):
        self.cse_dept = Department.objects.create(code="CSE", name="Computer Science & Engineering")
        self.aiml_dept = Department.objects.create(code="AIML", name="Artificial Intelligence")
        
        self.cse_course = Course.objects.create(
            code="BTECH-CSE",
            name="B.Tech Computer Science & Engineering",
            department=self.cse_dept,
            total_semesters=8
        )
        self.aiml_course = Course.objects.create(
            code="BTECH-AIML",
            name="B.Tech Artificial Intelligence",
            department=self.aiml_dept,
            total_semesters=8
        )

    def test_shared_subject_code_across_courses_allowed(self):
        """Subjects with identical codes (e.g. ESC301) can cleanly exist in different degree programs."""
        subj_cse = Subject.objects.create(
            code="ESC301",
            name="Analog and Digital Electronics",
            department=self.cse_dept,
            course=self.cse_course,
            semester=3,
            credits=Decimal("3.0"),
            subject_type="Theory"
        )
        subj_aiml = Subject.objects.create(
            code="ESC301",
            name="Analog and Digital Electronics",
            department=self.aiml_dept,
            course=self.aiml_course,
            semester=3,
            credits=Decimal("3.0"),
            subject_type="Theory"
        )
        self.assertEqual(subj_cse.code, subj_aiml.code)
        self.assertNotEqual(subj_cse.course, subj_aiml.course)
        self.assertEqual(Subject.objects.filter(code="ESC301").count(), 2)

    def test_duplicate_subject_code_within_same_course_rejected(self):
        """Within the exact same course, duplicate codes violate unique_together ('course', 'code')."""
        Subject.objects.create(
            code="PCC-CS301",
            name="Data Structure & Algorithms",
            department=self.cse_dept,
            course=self.cse_course,
            semester=3,
            credits=Decimal("3.0"),
            subject_type="Theory"
        )
        with self.assertRaises(IntegrityError):
            Subject.objects.create(
                code="PCC-CS301",
                name="Duplicate DSA Subject",
                department=self.cse_dept,
                course=self.cse_course,
                semester=3,
                credits=Decimal("3.0"),
                subject_type="Theory"
            )

    def test_fractional_credits_and_subject_types(self):
        """Subject models accept decimal credits (e.g. 1.5, 0.0) and valid subject types."""
        lab = Subject.objects.create(
            code="BS-PH191",
            name="Physics-I Laboratory",
            department=self.cse_dept,
            course=self.cse_course,
            semester=1,
            credits=Decimal("1.5"),
            subject_type="Practical"
        )
        mandatory = Subject.objects.create(
            code="MC-401",
            name="Environmental Sciences",
            department=self.cse_dept,
            course=self.cse_course,
            semester=4,
            credits=Decimal("0.0"),
            subject_type="Mandatory"
        )
        self.assertEqual(lab.credits, Decimal("1.5"))
        self.assertEqual(lab.subject_type, "Practical")
        self.assertEqual(mandatory.credits, Decimal("0.0"))
        self.assertEqual(mandatory.subject_type, "Mandatory")
