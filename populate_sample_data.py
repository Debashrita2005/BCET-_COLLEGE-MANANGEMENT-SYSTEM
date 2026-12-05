"""
Populate Comprehensive Sample / Demo Data for College Management System
Executes idempotently and creates production-style initial data with official
Bengal College of Engineering & Technology (BCET) Faculty Members.
"""
import os
import django
from datetime import date, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from academics.models import Department, Course, Subject
from teachers.models import Teacher
from students.models import Student
from attendance.models import AttendanceSession, AttendanceRecord
from marks.models import Mark
from assignments.models import Assignment, AssignmentSubmission
from notices.models import Notice
from timetable.models import TimetableSlot
from fees.models import Fee

User = get_user_model()

def populate():
    print("--- Starting College Management System Database Population ---")

    # 1. ADMIN USER
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@college.edu',
            'first_name': 'Chief Academic',
            'last_name': 'Administrator',
            'role': 'ADMIN',
            'is_staff': True,
            'is_superuser': True,
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print("[OK] Created Super Admin: admin (pass: admin123)")
    else:
        admin_user.set_password('admin123')
        admin_user.save()
        print("[OK] Updated Super Admin password: admin123")

    # 2. DEPARTMENTS (13 Academic Departments)
    depts_data = [
        ('CSE', 'Computer Science & Engineering', 2002, 'Department dedicated to computing theory, AI, and systems engineering.'),
        ('AIML', 'Computer Science and Engineering (AI & ML)', 2020, 'Department of CSE specializing in Artificial Intelligence and Machine Learning.'),
        ('DS', 'Computer Science and Engineering (Data Science)', 2020, 'Department of CSE specializing in Data Science and Big Data Analytics.'),
        ('IT', 'Information Technology', 2005, 'Department emphasizing network infrastructure, cloud architecture, and data engineering.'),
        ('ECE', 'Electronics & Communication Engineering', 2001, 'VLSI, embedded systems, signals, and telecom engineering.'),
        ('EE', 'Electrical Engineering', 2000, 'Power systems, circuits, control, and electrical machinery.'),
        ('CE', 'Civil Engineering', 2000, 'Structural engineering, environmental science, and smart city infrastructures.'),
        ('ME', 'Mechanical Engineering', 2000, 'Thermodynamics, robotics, CAD/CAM, and manufacturing.'),
        ('PHY', 'Department of Physics', 2000, 'Department of Physics under Basic Science & Humanities.'),
        ('MATH', 'Department of Mathematics', 2000, 'Department of Mathematics under Basic Science & Humanities.'),
        ('CHEM', 'Department of Chemistry', 2000, 'Department of Chemistry under Basic Science & Humanities.'),
        ('ENG', 'Department of English', 2000, 'Department of English and Humanities.'),
        ('MBA', 'Department of Business Administration', 2005, 'Management studies, marketing, finance, and business analytics.'),
    ]
    dept_objs = {}
    for code, name, year, desc in depts_data:
        d, _ = Department.objects.get_or_create(
            code=code,
            defaults={'name': name, 'established_year': year, 'description': desc}
        )
        if d.name != name:
            d.name = name
            d.description = desc
            d.save()
        dept_objs[code] = d
    print(f"[OK] Loaded {len(dept_objs)} Academic Departments")

    # 3. COURSES / PROGRAMS
    course_cse, _ = Course.objects.get_or_create(
        code='BTECH-CSE',
        defaults={'name': 'B.Tech in Computer Science & Engineering', 'department': dept_objs['CSE'], 'total_semesters': 8}
    )
    course_it, _ = Course.objects.get_or_create(
        code='BTECH-IT',
        defaults={'name': 'B.Tech in Information Technology', 'department': dept_objs['IT'], 'total_semesters': 8}
    )
    course_ece, _ = Course.objects.get_or_create(
        code='BTECH-ECE',
        defaults={'name': 'B.Tech in Electronics & Communication', 'department': dept_objs['ECE'], 'total_semesters': 8}
    )
    print("[OK] Loaded Academic Degree Programs")

    # Clean up legacy dummy teacher accounts if present
    legacy_usernames = ['teacher_tiyasha', 'teacher_debashrita', 'teacher_sudipta', 'teacher_ananya']
    User.objects.filter(username__in=legacy_usernames).delete()

    # 4. TEACHERS / FACULTY (Official BCET 2025 Faculty List - 100 Members across 13 Departments)
    teachers_data = [
        ('pramod.pal', 'pramod.pal@bcetdurgapur.ac.in', 'Prof. (Dr.) Pramod Kumar', 'Pal', 'BCET-CSE-001', 'CSE', 'Professor', 'Ph.D', '9832001001', 'CSE Block - Room 201'),
        ('ratul.majumdar', 'ratul.majumdar@bcetdurgapur.ac.in', 'Prof. (Dr.) Ratul Kumar', 'Majumdar', 'BCET-CSE-002', 'CSE', 'Professor', 'Ph.D', '9832001002', 'CSE Block - Room 202'),
        ('kousik.roy', 'kousik.roy@bcetdurgapur.ac.in', 'Prof. (Dr.) Kousik', 'Roy', 'BCET-CSE-003', 'CSE', 'Professor', 'Ph.D', '9832001003', 'CSE Block - Room 203'),
        ('dibyendu.mukherjee', 'dibyendu.mukherjee@bcetdurgapur.ac.in', 'Dr. Dibyendu', 'Mukherjee', 'BCET-CSE-004', 'CSE', 'Associate Professor', 'Ph.D', '9832001004', 'CSE Block - Room 204'),
        ('rakhi.das', 'rakhi.das@bcetdurgapur.ac.in', 'Dr. Rakhi', 'Das', 'BCET-CSE-005', 'CSE', 'Associate Professor', 'Ph.D', '9832001005', 'CSE Block - Room 205'),
        ('abdul.rahim', 'abdul.rahim@bcetdurgapur.ac.in', 'Sk. Abdul', 'Rahim', 'BCET-CSE-006', 'CSE', 'Assistant Professor', 'M.TECH', '9832001006', 'CSE Block - Room 206'),
        ('swarup.choudhury', 'swarup.choudhury@bcetdurgapur.ac.in', 'Mr. Swarup Kumar Hazra', 'Choudhury', 'BCET-CSE-007', 'CSE', 'Assistant Professor', 'M.TECH', '9832001007', 'CSE Block - Room 207'),
        ('bidisha.roy', 'bidisha.roy@bcetdurgapur.ac.in', 'Mrs. Bidisha', 'Roy', 'BCET-CSE-008', 'CSE', 'Assistant Professor', 'M.TECH', '9832001008', 'CSE Block - Room 208'),
        ('debasree.sarkar', 'debasree.sarkar@bcetdurgapur.ac.in', 'Mrs. Debasree', 'Sarkar', 'BCET-CSE-009', 'CSE', 'Assistant Professor', 'ME', '9832001009', 'CSE Block - Room 209'),
        ('rohit.nonia', 'rohit.nonia@bcetdurgapur.ac.in', 'Mr. Rohit Kr.', 'Nonia', 'BCET-CSE-010', 'CSE', 'Assistant Professor', 'M.TECH', '9832001010', 'CSE Block - Room 210'),
        ('arnab.chatterjee', 'arnab.chatterjee@bcetdurgapur.ac.in', 'Mr. Arnab', 'Chatterjee', 'BCET-CSE-011', 'CSE', 'Assistant Professor', 'ME', '9832001011', 'CSE Block - Room 211'),
        ('faizal.khan', 'faizal.khan@bcetdurgapur.ac.in', 'Mr. Faizal', 'Khan', 'BCET-CSE-012', 'CSE', 'Assistant Professor', 'M.TECH', '9832001012', 'CSE Block - Room 212'),
        ('rimpa.datta', 'rimpa.datta@bcetdurgapur.ac.in', 'Ms. Rimpa', 'Datta', 'BCET-CSE-013', 'CSE', 'Assistant Professor', 'M.TECH', '9832001013', 'CSE Block - Room 213'),
        ('puja.chakraborty', 'puja.chakraborty@bcetdurgapur.ac.in', 'Mrs. Puja', 'Chakraborty', 'BCET-CSE-014', 'CSE', 'Assistant Professor', 'M.TECH', '9832001014', 'CSE Block - Room 214'),
        ('priya.das', 'priya.das@bcetdurgapur.ac.in', 'Ms. Priya', 'Das', 'BCET-CSE-015', 'CSE', 'Assistant Professor', 'M.TECH', '9832001015', 'CSE Block - Room 215'),
        ('sanchita.ghosh', 'sanchita.ghosh@bcetdurgapur.ac.in', 'Ms. Sanchita', 'Ghosh', 'BCET-CSE-016', 'CSE', 'Assistant Professor', 'M.TECH', '9832001016', 'CSE Block - Room 216'),
        ('lab.mudi', 'lab.mudi@bcetdurgapur.ac.in', 'Mr. Lab Kumar', 'Mudi', 'BCET-CSE-017', 'CSE', 'Assistant Professor', 'M.TECH', '9832001017', 'CSE Block - Room 217'),
        ('soubhik.ghosh', 'soubhik.ghosh@bcetdurgapur.ac.in', 'Mr. Soubhik', 'Ghosh', 'BCET-CSE-018', 'CSE', 'Assistant Professor', 'M.TECH', '9832001018', 'CSE Block - Room 218'),
        ('prashant.chandan', 'prashant.chandan@bcetdurgapur.ac.in', 'Mr. Prashant Kumar', 'Chandan', 'BCET-CSE-019', 'CSE', 'Assistant Professor', 'M.TECH', '9832001019', 'CSE Block - Room 219'),
        ('jhuntu', 'jhuntu@bcetdurgapur.ac.in', 'Mr.', 'Jhuntu', 'BCET-CSE-020', 'CSE', 'Assistant Professor', 'M.TECH', '9832001020', 'CSE Block - Room 220'),
        ('sayantan.saha', 'sayantan.saha@bcetdurgapur.ac.in', 'Mr. Sayantan', 'Saha', 'BCET-CSE-021', 'CSE', 'Assistant Professor', 'M.TECH', '9832001021', 'CSE Block - Room 221'),
        ('animesh.sarkar', 'animesh.sarkar@bcetdurgapur.ac.in', 'Mr. Animesh', 'Sarkar', 'BCET-CSE-022', 'CSE', 'Assistant Professor', 'M.TECH', '9832001022', 'CSE Block - Room 222'),
        ('mithu.mal', 'mithu.mal@bcetdurgapur.ac.in', 'Ms. Mithu', 'Mal', 'BCET-CSE-023', 'CSE', 'Assistant Professor', 'M.TECH', '9832001023', 'CSE Block - Room 223'),
        ('barun.maity', 'barun.maity@bcetdurgapur.ac.in', 'Mr. Barun', 'Maity', 'BCET-CSE-024', 'CSE', 'Assistant Professor', 'M.TECH', '9832001024', 'CSE Block - Room 224'),
        ('prasanna.roy', 'prasanna.roy@bcetdurgapur.ac.in', 'Mr. Prasanna', 'Roy', 'BCET-CSE-025', 'CSE', 'Assistant Professor', 'M.TECH', '9832001025', 'CSE Block - Room 225'),
        ('soumen.das', 'soumen.das@bcetdurgapur.ac.in', 'Mr. Soumen', 'Das', 'BCET-CSE-026', 'CSE', 'Assistant Professor', 'ME', '9832001026', 'CSE Block - Room 226'),
        ('brijesh.choudhury', 'brijesh.choudhury@bcetdurgapur.ac.in', 'Mr. Brijesh Kr.', 'Choudhury', 'BCET-CSE-027', 'CSE', 'Assistant Professor', 'M.TECH', '9832001027', 'CSE Block - Room 227'),
        ('sajal.chakraborty', 'sajal.chakraborty@bcetdurgapur.ac.in', 'Mr. Sajal', 'Chakraborty', 'BCET-CSE-028', 'CSE', 'Assistant Professor', 'M.TECH', '9832001028', 'CSE Block - Room 228'),
        ('somnath.maji', 'somnath.maji@bcetdurgapur.ac.in', 'Mr. Somnath', 'Maji', 'BCET-CSE-029', 'CSE', 'Assistant Professor', 'M.TECH', '9832001029', 'CSE Block - Room 229'),
        ('mohit.halder', 'mohit.halder@bcetdurgapur.ac.in', 'Mr. Mohit Kumar', 'Halder', 'BCET-CSE-030', 'CSE', 'Assistant Professor', 'M.TECH', '9832001030', 'CSE Block - Room 230'),
        ('soumajit.paramanik', 'soumajit.paramanik@bcetdurgapur.ac.in', 'Mr. Soumajit', 'Paramanik', 'BCET-CSE-031', 'CSE', 'Assistant Professor', 'M.TECH', '9832001031', 'CSE Block - Room 231'),
        ('ramiz.raja', 'ramiz.raja@bcetdurgapur.ac.in', 'Mr. Ramiz', 'Raja', 'BCET-CSE-032', 'CSE', 'Assistant Professor', 'M.TECH', '9832001032', 'CSE Block - Room 232'),
        ('subhadip.das', 'subhadip.das@bcetdurgapur.ac.in', 'Mr. Subhadip', 'Das', 'BCET-CSE-033', 'CSE', 'Assistant Professor', 'M.TECH', '9832001033', 'CSE Block - Room 233'),
        ('sourav.sahoo', 'sourav.sahoo@bcetdurgapur.ac.in', 'Mr. Sourav', 'Sahoo', 'BCET-CSE-034', 'CSE', 'Assistant Professor', 'M.TECH', '9832001034', 'CSE Block - Room 234'),
        ('nilamoy.sen', 'nilamoy.sen@bcetdurgapur.ac.in', 'Mr. Nilamoy', 'Sen', 'BCET-CSE-035', 'CSE', 'Assistant Professor', 'M.TECH', '9832001035', 'CSE Block - Room 235'),
        ('anusruti.mitra', 'anusruti.mitra@bcetdurgapur.ac.in', 'Ms. Anusruti', 'Mitra', 'BCET-AIML-001', 'AIML', 'Assistant Professor', 'M.TECH', '9832001036', 'AI & ML Lab Block - Room 101'),
        ('ananya.shee', 'ananya.shee@bcetdurgapur.ac.in', 'Ms. Ananya', 'Shee', 'BCET-AIML-002', 'AIML', 'Assistant Professor', 'M.TECH', '9832001037', 'AI & ML Lab Block - Room 102'),
        ('abhijit.bandyopadhyay', 'abhijit.bandyopadhyay@bcetdurgapur.ac.in', 'Mr. Abhijit', 'Bandyopadhyay', 'BCET-AIML-003', 'AIML', 'Assistant Professor', 'M.TECH', '9832001038', 'AI & ML Lab Block - Room 103'),
        ('ojha.manish', 'ojha.manish@bcetdurgapur.ac.in', 'Mr. Ojha Manish', 'Kumar', 'BCET-DS-001', 'DS', 'Assistant Professor', 'M.TECH', '9832001039', 'Data Science Lab - Room 201'),
        ('apurba.patra', 'apurba.patra@bcetdurgapur.ac.in', 'Mr. Apurba', 'Patra', 'BCET-DS-002', 'DS', 'Assistant Professor', 'M.TECH', '9832001040', 'Data Science Lab - Room 202'),
        ('arpana.rawal', 'arpana.rawal@bcetdurgapur.ac.in', 'Dr. Arpana', 'Rawal', 'BCET-IT-001', 'IT', 'Professor', 'Ph.D', '9832001041', 'IT Block - Room 301'),
        ('santanu.modak', 'santanu.modak@bcetdurgapur.ac.in', 'Dr. Santanu', 'Modak', 'BCET-IT-002', 'IT', 'Associate Professor & HOD', 'Ph.D', '9832001042', 'IT Block - Room 302 (HOD Office)'),
        ('sangeeta.sen', 'sangeeta.sen@bcetdurgapur.ac.in', 'Dr. Sangeeta', 'Sen', 'BCET-IT-003', 'IT', 'Assistant Professor', 'Ph.D', '9832001043', 'IT Block - Room 303'),
        ('biplab.palye', 'biplab.palye@bcetdurgapur.ac.in', 'Mr. Biplab', 'Palye', 'BCET-IT-004', 'IT', 'Assistant Professor', 'M.Tech, MBA', '9832001044', 'IT Block - Room 304'),
        ('shiv.prasad', 'shiv.prasad@bcetdurgapur.ac.in', 'Mr. Shiv', 'Prasad', 'BCET-IT-005', 'IT', 'Assistant Professor', 'M.Tech', '9832001045', 'IT Block - Room 305'),
        ('dipankar.das', 'dipankar.das@bcetdurgapur.ac.in', 'Mr. Dipankar', 'Das', 'BCET-IT-006', 'IT', 'Assistant Professor', 'M.Tech', '9832001046', 'IT Block - Room 306'),
        ('kamini.kanchan', 'kamini.kanchan@bcetdurgapur.ac.in', 'Mrs. Kamini', 'Kanchan', 'BCET-IT-007', 'IT', 'Assistant Professor', 'M.Tech', '9832001047', 'IT Block - Room 307'),
        ('somnath.mondal', 'somnath.mondal@bcetdurgapur.ac.in', 'Mr. Somnath', 'Mondal', 'BCET-IT-008', 'IT', 'Assistant Professor', 'M.Tech', '9832001048', 'IT Block - Room 308'),
        ('sudip.chakraborty', 'sudip.chakraborty@bcetdurgapur.ac.in', 'Mr. Sudip', 'Chakraborty', 'BCET-IT-009', 'IT', 'Assistant Professor', 'M.Tech', '9832001049', 'IT Block - Room 309'),
        ('rajanya.bose', 'rajanya.bose@bcetdurgapur.ac.in', 'Mrs. Rajanya', 'Bose', 'BCET-IT-010', 'IT', 'Assistant Professor', 'M.Tech', '9832001050', 'IT Block - Room 310'),
        ('pulak.maji', 'pulak.maji@bcetdurgapur.ac.in', 'Mr. Pulak', 'Maji', 'BCET-IT-011', 'IT', 'Assistant Professor', 'M.Tech', '9832001051', 'IT Block - Room 311'),
        ('paban.halder', 'paban.halder@bcetdurgapur.ac.in', 'Mr. Paban', 'Halder', 'BCET-IT-012', 'IT', 'Assistant Professor', 'M.Tech', '9832001052', 'IT Block - Room 312'),
        ('biplab.mahapatra', 'biplab.mahapatra@bcetdurgapur.ac.in', 'Mr. Biplab', 'Mahapatra', 'BCET-IT-013', 'IT', 'Assistant Professor', 'M.Tech', '9832001053', 'IT Block - Room 313'),
        ('purba.mukhopadhyay', 'purba.mukhopadhyay@bcetdurgapur.ac.in', 'Ms. Purba', 'Mukhopadhyay', 'BCET-IT-014', 'IT', 'Assistant Professor', 'M.Tech', '9832001054', 'IT Block - Room 314'),
        ('ved.roy', 'ved.roy@bcetdurgapur.ac.in', 'Dr. Ved Prakash', 'Roy', 'BCET-ECE-001', 'ECE', 'Associate Professor & HOD', 'Ph.D', '9832001055', 'ECE Block - Room 101 (HOD Office)'),
        ('gopal.das', 'gopal.das@bcetdurgapur.ac.in', 'Mr. Gopal Chandra', 'Das', 'BCET-ECE-002', 'ECE', 'Assistant Professor', 'M.Tech', '9832001056', 'ECE Block - Room 102'),
        ('tanmoy.bose', 'tanmoy.bose@bcetdurgapur.ac.in', 'Mr. Tanmoy', 'Bose', 'BCET-ECE-003', 'ECE', 'Assistant Professor', 'M.Tech', '9832001057', 'ECE Block - Room 103'),
        ('ramapati.patra', 'ramapati.patra@bcetdurgapur.ac.in', 'Mr. Ramapati', 'Patra', 'BCET-ECE-004', 'ECE', 'Assistant Professor', 'M.Tech', '9832001058', 'ECE Block - Room 104'),
        ('sourav.maji', 'sourav.maji@bcetdurgapur.ac.in', 'Mr. Sourav', 'Maji', 'BCET-ECE-005', 'ECE', 'Assistant Professor', 'M.Tech', '9832001059', 'ECE Block - Room 105'),
        ('mrityunjay.sarkar', 'mrityunjay.sarkar@bcetdurgapur.ac.in', 'Mr. Mrityunjay', 'Sarkar', 'BCET-ECE-006', 'ECE', 'Assistant Professor', 'M.Tech', '9832001060', 'ECE Block - Room 106'),
        ('subhankar.shome', 'subhankar.shome@bcetdurgapur.ac.in', 'Dr. Subhankar', 'Shome', 'BCET-ECE-007', 'ECE', 'Assistant Professor', 'Ph.D', '9832001061', 'ECE Block - Room 107'),
        ('moutusi.konar', 'moutusi.konar@bcetdurgapur.ac.in', 'Ms. Moutusi', 'Konar', 'BCET-ECE-008', 'ECE', 'Assistant Professor', 'M.Tech', '9832001062', 'ECE Block - Room 108'),
        ('p.prasad', 'p.prasad@bcetdurgapur.ac.in', 'Dr. P. K.', 'Prasad', 'BCET-EE-001', 'EE', 'Principal & Professor', 'Ph.D', '9832001063', 'Administrative Block - Principal Office'),
        ('ashish.sinha', 'ashish.sinha@bcetdurgapur.ac.in', 'Dr. Ashish Kumar', 'Sinha', 'BCET-EE-002', 'EE', 'Associate Professor', 'Ph.D', '9832001064', 'EE Block - Room 201'),
        ('kamaljeet.kaur', 'kamaljeet.kaur@bcetdurgapur.ac.in', 'Mrs. Kamaljeet', 'Kaur', 'BCET-EE-003', 'EE', 'Assistant Professor', 'M.Tech', '9832001065', 'EE Block - Room 202'),
        ('sudip.chowdhury', 'sudip.chowdhury@bcetdurgapur.ac.in', 'Mr. Sudip', 'Chowdhury', 'BCET-EE-004', 'EE', 'Assistant Professor', 'M.Tech', '9832001066', 'EE Block - Room 203'),
        ('rick.sarkar', 'rick.sarkar@bcetdurgapur.ac.in', 'Mr. Rick', 'Sarkar', 'BCET-EE-005', 'EE', 'Assistant Professor', 'M.Tech', '9832001067', 'EE Block - Room 204'),
        ('mainak.mukherjee', 'mainak.mukherjee@bcetdurgapur.ac.in', 'Mr. Mainak', 'Mukherjee', 'BCET-EE-006', 'EE', 'Assistant Professor', 'M.Tech', '9832001068', 'EE Block - Room 205'),
        ('prabali.dutta', 'prabali.dutta@bcetdurgapur.ac.in', 'Mrs. Prabali', 'Dutta', 'BCET-CE-001', 'CE', 'Assistant Professor & HOD', 'M.Tech', '9832001069', 'Civil Block - Room 101 (HOD Office)'),
        ('tapan.saha', 'tapan.saha@bcetdurgapur.ac.in', 'Dr. Tapan Kumar', 'Saha', 'BCET-CE-002', 'CE', 'Associate Professor', 'Ph.D', '9832001070', 'Civil Block - Room 102'),
        ('mukchand', 'mukchand@bcetdurgapur.ac.in', 'Mr. Mukchand', 'Kumar', 'BCET-CE-003', 'CE', 'Assistant Professor', 'M.Tech', '9832001071', 'Civil Block - Room 103'),
        ('bishal.chakraborty', 'bishal.chakraborty@bcetdurgapur.ac.in', 'Mr. Bishal', 'Chakraborty', 'BCET-CE-004', 'CE', 'Assistant Professor', 'M.Tech', '9832001072', 'Civil Block - Room 104'),
        ('nirmal.das', 'nirmal.das@bcetdurgapur.ac.in', 'Dr. Nirmal Kanti', 'Das', 'BCET-ME-001', 'ME', 'Professor', 'Ph.D', '9832001073', 'ME Block - Room 101'),
        ('mintu.ghosh', 'mintu.ghosh@bcetdurgapur.ac.in', 'Mr. Mintu', 'Ghosh', 'BCET-ME-002', 'ME', 'Assistant Professor & HOD', 'M.Tech', '9832001074', 'ME Block - Room 102 (HOD Office)'),
        ('atwari.rawani', 'atwari.rawani@bcetdurgapur.ac.in', 'Dr. Atwari', 'Rawani', 'BCET-ME-003', 'ME', 'Assistant Professor', 'Ph.D', '9832001075', 'ME Block - Room 103'),
        ('gautam.pal', 'gautam.pal@bcetdurgapur.ac.in', 'Mr. Gautam Kr.', 'Pal', 'BCET-ME-004', 'ME', 'Assistant Professor', 'M.Tech', '9832001076', 'ME Block - Room 104'),
        ('benoy.sarkar', 'benoy.sarkar@bcetdurgapur.ac.in', 'Mr. Benoy', 'Sarkar', 'BCET-ME-005', 'ME', 'Assistant Professor', 'M.Tech', '9832001077', 'ME Block - Room 105'),
        ('ravi.mandal', 'ravi.mandal@bcetdurgapur.ac.in', 'Mr. Ravi Shankar', 'Mandal', 'BCET-ME-006', 'ME', 'Assistant Professor', 'M.Tech', '9832001078', 'ME Block - Room 106'),
        ('prabhakar.ray', 'prabhakar.ray@bcetdurgapur.ac.in', 'Mr. Prabhakar', 'Ray', 'BCET-ME-007', 'ME', 'Assistant Professor', 'M.Tech', '9832001079', 'ME Block - Room 107'),
        ('bodhisattwa.chatterjee', 'bodhisattwa.chatterjee@bcetdurgapur.ac.in', 'Mr. Bodhisattwa', 'Chatterjee', 'BCET-ME-008', 'ME', 'Assistant Professor', 'B.Tech', '9832001080', 'ME Block - Room 108'),
        ('subrata.ghosh', 'subrata.ghosh@bcetdurgapur.ac.in', 'Mr. Subrata', 'Ghosh', 'BCET-ME-009', 'ME', 'Assistant Professor', 'B.Tech', '9832001081', 'ME Block - Room 109'),
        ('binoy.jha', 'binoy.jha@bcetdurgapur.ac.in', 'Mr. Binoy Kr.', 'Jha', 'BCET-ME-010', 'ME', 'Workshop Superintendent', 'B.Tech', '9832001082', 'Central Workshop Office'),
        ('rajesh.agrawalla', 'rajesh.agrawalla@bcetdurgapur.ac.in', 'Dr. Rajesh Kr.', 'Agrawalla', 'BCET-PHY-001', 'PHY', 'Associate Professor & HOD', 'Ph.D', '9832001083', 'Basic Science Block - Room 401'),
        ('buddhadeb.chatterjee', 'buddhadeb.chatterjee@bcetdurgapur.ac.in', 'Mr. Buddhadeb', 'Chatterjee', 'BCET-PHY-002', 'PHY', 'Assistant Professor', 'M.Sc(Physics)', '9832001084', 'Basic Science Block - Room 402'),
        ('avirup.roy', 'avirup.roy@bcetdurgapur.ac.in', 'Mr. Avirup', 'Roy', 'BCET-PHY-003', 'PHY', 'Assistant Professor', 'M.Sc(Physics)', '9832001085', 'Basic Science Block - Room 403'),
        ('avijit.ghosh', 'avijit.ghosh@bcetdurgapur.ac.in', 'Mr. Avijit', 'Ghosh', 'BCET-MATH-001', 'MATH', 'Assistant Professor & HOD', 'M.Sc(Math)', '9832001086', 'Basic Science Block - Room 405'),
        ('prabhas.sen', 'prabhas.sen@bcetdurgapur.ac.in', 'Mr. Prabhas Kr.', 'Sen', 'BCET-MATH-002', 'MATH', 'Assistant Professor', 'M.Sc(Math)', '9832001087', 'Basic Science Block - Room 406'),
        ('kartick.fentri', 'kartick.fentri@bcetdurgapur.ac.in', 'Mr. Kartick Chandra', 'Fentri', 'BCET-MATH-003', 'MATH', 'Assistant Professor', 'M.Sc(Math)', '9832001088', 'Basic Science Block - Room 407'),
        ('subhashis.das', 'subhashis.das@bcetdurgapur.ac.in', 'Dr. Subhashis', 'Das', 'BCET-MATH-004', 'MATH', 'Assistant Professor', 'Ph.D', '9832001089', 'Basic Science Block - Room 408'),
        ('riti.gupta', 'riti.gupta@bcetdurgapur.ac.in', 'Ms. Riti', 'Gupta', 'BCET-MATH-005', 'MATH', 'Assistant Professor', 'M.Sc(Math)', '9832001090', 'Basic Science Block - Room 409'),
        ('bibekanada.adhya', 'bibekanada.adhya@bcetdurgapur.ac.in', 'Mr. Bibekanada', 'Adhya', 'BCET-MATH-006', 'MATH', 'Assistant Professor', 'M.Sc(Math)', '9832001091', 'Basic Science Block - Room 410'),
        ('dinesh.de', 'dinesh.de@bcetdurgapur.ac.in', 'Dr. Dinesh', 'De', 'BCET-CHEM-001', 'CHEM', 'Assistant Professor', 'Ph.D', '9832001092', 'Basic Science Block - Room 412'),
        ('neha.bhujal', 'neha.bhujal@bcetdurgapur.ac.in', 'Ms. Neha', 'Bhujal', 'BCET-CHEM-002', 'CHEM', 'Assistant Professor', 'M.Sc', '9832001093', 'Basic Science Block - Room 413'),
        ('anisha.purkait', 'anisha.purkait@bcetdurgapur.ac.in', 'Dr. Anisha', 'Purkait', 'BCET-CHEM-003', 'CHEM', 'Assistant Professor', 'Ph.D', '9832001094', 'Basic Science Block - Room 414'),
        ('supriya.banik', 'supriya.banik@bcetdurgapur.ac.in', 'Mrs. Supriya Saha', 'Banik', 'BCET-ENG-001', 'ENG', 'Assistant Professor & HOD', 'M.A (Eng)', '9832001095', 'Humanities Block - Room 301'),
        ('tanay.biswas', 'tanay.biswas@bcetdurgapur.ac.in', 'Mr. Tanay', 'Biswas', 'BCET-ENG-002', 'ENG', 'Assistant Professor', 'M.A (Eng)', '9832001096', 'Humanities Block - Room 302'),
        ('sneha.chowdhury', 'sneha.chowdhury@bcetdurgapur.ac.in', 'Ms. Sneha', 'Chowdhury', 'BCET-ENG-003', 'ENG', 'Assistant Professor', 'M.A (Eng)', '9832001097', 'Humanities Block - Room 303'),
        ('somraj.banerjee', 'somraj.banerjee@bcetdurgapur.ac.in', 'Mr. Somraj', 'Banerjee', 'BCET-MBA-001', 'MBA', 'Assistant Professor & HOD', 'MBA', '9832001098', 'Management Block - Room 201'),
        ('priyanko.mukherjee', 'priyanko.mukherjee@bcetdurgapur.ac.in', 'Mr. Priyanko', 'Mukherjee', 'BCET-MBA-002', 'MBA', 'Assistant Professor', 'Master of Marketing Management', '9832001099', 'Management Block - Room 202'),
        ('sarmistha.ghatak', 'sarmistha.ghatak@bcetdurgapur.ac.in', 'Ms. Sarmistha', 'Ghatak', 'BCET-MBA-003', 'MBA', 'Assistant Professor', 'MBA', '9832001100', 'Management Block - Room 203'),
    ]
    teacher_objs = {}
    for uname, email, fname, lname, tid, dcode, desig, qual, ph, room in teachers_data:
        u, _ = User.objects.get_or_create(
            username=uname,
            defaults={'email': email, 'first_name': fname, 'last_name': lname, 'role': 'TEACHER', 'phone': ph}
        )
        u.set_password('teacher123')
        u.first_name = fname
        u.last_name = lname
        u.role = 'TEACHER'
        u.email = email
        u.phone = ph
        u.save()

        t, _ = Teacher.objects.get_or_create(
            user=u,
            defaults={
                'teacher_id': tid,
                'department': dept_objs[dcode],
                'designation': desig,
                'qualification': qual,
                'phone': ph,
                'office_room': room,
                'joining_date': date(2021, 7, 15)
            }
        )
        t.teacher_id = tid
        t.department = dept_objs[dcode]
        t.designation = desig
        t.qualification = qual
        t.phone = ph
        t.office_room = room
        t.save()
        teacher_objs[uname] = t
    print(f"[OK] Loaded {len(teacher_objs)} Official BCET Faculty Members (Self-service activation & password set via /register/ or /set-password/)")

    # 5. SUBJECTS (Semester 5 B.Tech CSE)
    subjects_data = [
        ('CS501', 'Database Management Systems', dept_objs['CSE'], course_cse, 5, 4, teacher_objs['pramod.pal']),
        ('CS502', 'Operating Systems', dept_objs['CSE'], course_cse, 5, 4, teacher_objs['ratul.majumdar']),
        ('CS503', 'Design and Analysis of Algorithms', dept_objs['CSE'], course_cse, 5, 4, teacher_objs['kousik.roy']),
        ('CS504', 'Computer Networks', dept_objs['CSE'], course_cse, 5, 3, teacher_objs['dibyendu.mukherjee']),
        ('CS505', 'Software Engineering', dept_objs['CSE'], course_cse, 5, 3, teacher_objs['rakhi.das']),
    ]
    subject_objs = {}
    for code, name, dept, crs, sem, cred, tch in subjects_data:
        s, _ = Subject.objects.get_or_create(
            course=crs,
            code=code,
            defaults={'name': name, 'department': dept, 'semester': sem, 'credits': cred, 'teacher': tch}
        )
        s.teacher = tch
        s.save()
        subject_objs[code] = s
    print(f"[OK] Loaded {len(subject_objs)} Semester 5 Academic Subjects")

    # 6. STUDENTS & INDIVIDUAL REGISTRATION
    # Real students register individually through the online portal: http://127.0.0.1:8000/register/
    # Demo seeding is decoupled so the seven hardcoded demo students are NOT automatically created.
    existing_students = list(Student.objects.filter(status='Active').select_related('user', 'department', 'course'))

    # Only seed sample demo students if explicitly requested with --include-demo-students flag and no students exist
    seed_demo_flag = '--include-demo-students' in sys.argv
    if seed_demo_flag and not existing_students:
        students_data = [
            ('student_rahul', 'rahul@student.college.edu', 'Rahul', 'Sharma', 'STU2024001', '12500124101', 'Male', date(2004, 5, 12), '9811122331', 'Kolkata, WB', 'Manoj Sharma', '9811122330'),
            ('student_priya', 'priya@student.college.edu', 'Priya', 'Das', 'STU2024002', '12500124102', 'Female', date(2004, 8, 20), '9811122332', 'Salt Lake, Kolkata', 'Alok Das', '9811122339'),
            ('student_arpan', 'arpan@student.college.edu', 'Arpan', 'Ghosh', 'STU2024003', '12500124103', 'Male', date(2003, 11, 5), '9811122333', 'Howrah, WB', 'Bimal Ghosh', '9811122338'),
            ('student_sneha', 'sneha@student.college.edu', 'Sneha', 'Mukherjee', 'STU2024004', '12500124104', 'Female', date(2004, 3, 15), '9811122334', 'New Town, Kolkata', 'Pradip Mukherjee', '9811122337'),
            ('student_rohit', 'rohit@student.college.edu', 'Rohit', 'Verma', 'STU2024005', '12500124105', 'Male', date(2003, 9, 28), '9811122335', 'Siliguri, WB', 'Rajesh Verma', '9811122336'),
            ('student_ananya', 'ananya.roy@student.college.edu', 'Ananya', 'Roy', 'STU2024006', '12500124106', 'Female', date(2004, 1, 10), '9811122336', 'Durgapur, WB', 'Subhash Roy', '9811122335'),
            ('student_sourav', 'sourav@student.college.edu', 'Sourav', 'Paul', 'STU2024007', '12500124107', 'Male', date(2003, 12, 19), '9811122337', 'Burdwan, WB', 'Tapan Paul', '9811122334'),
        ]
        student_objs = []
        for uname, email, fname, lname, sid, roll, gender, dob, ph, addr, gname, gphone in students_data:
            u, _ = User.objects.get_or_create(
                username=uname,
                defaults={'email': email, 'first_name': fname, 'last_name': lname, 'role': 'STUDENT', 'phone': ph}
            )
            u.set_password('student123')
            u.save()

            s, _ = Student.objects.get_or_create(
                user=u,
                defaults={
                    'student_id': sid,
                    'roll_number': roll,
                    'department': dept_objs['CSE'],
                    'course': course_cse,
                    'semester': 5,
                    'gender': gender,
                    'date_of_birth': dob,
                    'phone': ph,
                    'address': addr,
                    'guardian_name': gname,
                    'guardian_phone': gphone,
                    'admission_date': date(2022, 8, 1),
                    'status': 'Active'
                }
            )
            student_objs.append(s)
        print(f"[OK] Seeded {len(student_objs)} Demo Students (--include-demo-students)")
    else:
        student_objs = existing_students
        print(f"[OK] Connected to {len(student_objs)} Real Enrolled Students from Database (Individual Registration Active)")

    # 7. ATTENDANCE SESSIONS & ATTENDANCE RECORDS
    today = date.today()
    session_count = 0
    record_count = 0
    for subj_code, subj in subject_objs.items():
        for i in range(1, 15):
            dt = today - timedelta(days=(i * 2))
            if dt.weekday() < 5:
                sess, created = AttendanceSession.objects.get_or_create(
                    subject=subj,
                    date=dt,
                    semester=subj.semester,
                    defaults={'teacher': subj.teacher}
                )
                session_count += 1
                for stu in student_objs:
                    is_present = True
                    if stu.roll_number == '12500124105' and i % 3 == 0:
                        is_present = False
                    elif stu.roll_number == '12500124107' and dt.weekday() == 1:
                        is_present = False

                    AttendanceRecord.objects.get_or_create(
                        session=sess,
                        student=stu,
                        defaults={'status': 'Present' if is_present else 'Absent'}
                    )
                    record_count += 1
    print(f"[OK] Loaded {session_count} Class Attendance Sessions ({record_count} Attendance Records)")

    # 8. EXAMINATION MARKS
    if student_objs:
        marks_entries = [
            (0, subject_objs['CS501'], 'Mid Semester', Decimal('84.00'), Decimal('100.00')),
            (0, subject_objs['CS502'], 'Mid Semester', Decimal('78.50'), Decimal('100.00')),
            (0, subject_objs['CS503'], 'Mid Semester', Decimal('88.00'), Decimal('100.00')),
            (0, subject_objs['CS504'], 'Mid Semester', Decimal('82.00'), Decimal('100.00')),
            (0, subject_objs['CS505'], 'Mid Semester', Decimal('91.50'), Decimal('100.00')),
            (0, subject_objs['CS501'], 'Internal', Decimal('24.00'), Decimal('25.00')),
            (0, subject_objs['CS502'], 'Internal', Decimal('22.50'), Decimal('25.00')),
            (1, subject_objs['CS501'], 'Mid Semester', Decimal('92.00'), Decimal('100.00')),
            (1, subject_objs['CS502'], 'Mid Semester', Decimal('86.00'), Decimal('100.00')),
            (1, subject_objs['CS503'], 'Mid Semester', Decimal('89.50'), Decimal('100.00')),
            (2, subject_objs['CS501'], 'Mid Semester', Decimal('68.00'), Decimal('100.00')),
            (2, subject_objs['CS502'], 'Mid Semester', Decimal('72.00'), Decimal('100.00')),
        ]
        mark_count = 0
        for sidx, subj, etype, obt, maxm in marks_entries:
            if sidx < len(student_objs):
                stu = student_objs[sidx]
                Mark.objects.get_or_create(
                    student=stu,
                    subject=subj,
                    exam_type=etype,
                    semester=5,
                    defaults={'marks_obtained': obt, 'maximum_marks': maxm, 'entered_by': subj.teacher}
                )
                mark_count += 1
        print(f"[OK] Loaded {mark_count} Examination & Assessment Marks")

    # 9. ASSIGNMENTS & SUBMISSIONS
    assign1, _ = Assignment.objects.get_or_create(
        title='Relational Schema Design & E-R Diagram Modeling',
        subject=subject_objs['CS501'],
        defaults={
            'description': 'Construct a normalized BCNF relational schema for an online hospital management portal. Include ER diagrams and primary/foreign key definitions.',
            'teacher': teacher_objs['pramod.pal'],
            'deadline': timezone.now() + timedelta(days=7),
        }
    )

    assign2, _ = Assignment.objects.get_or_create(
        title='Process Scheduling Simulation Algorithm (Round Robin & SJF)',
        subject=subject_objs['CS502'],
        defaults={
            'description': 'Implement CPU scheduling algorithms in C or Python. Calculate average turnaround and waiting times for simulated burst time batches.',
            'teacher': teacher_objs['ratul.majumdar'],
            'deadline': timezone.now() + timedelta(days=12),
        }
    )

    assign3, _ = Assignment.objects.get_or_create(
        title='Dynamic Programming Problem Set: Knapsack & LCS',
        subject=subject_objs['CS503'],
        defaults={
            'description': 'Solve and write mathematical memoization recurrence relations for 0/1 Knapsack and Longest Common Subsequence problems.',
            'teacher': teacher_objs['kousik.roy'],
            'deadline': timezone.now() - timedelta(days=2),
        }
    )

    # Submissions
    AssignmentSubmission.objects.get_or_create(
        assignment=assign1,
        student=student_objs[0],
        defaults={
            'submission_text': 'Completed ER schema with full 3NF normalization. GitHub: https://github.com/rahul-college/dbms-milestone-1',
            'status': 'Submitted',
            'marks_awarded': Decimal('24.00'),
            'remarks': 'Excellent schema documentation and foreign key indexing.'
        }
    )

    AssignmentSubmission.objects.get_or_create(
        assignment=assign3,
        student=student_objs[0],
        defaults={
            'submission_text': 'Completed DP recurrence proofs and Python benchmarks.',
            'status': 'Submitted',
            'marks_awarded': Decimal('28.50'),
            'remarks': 'Very clear dynamic programming matrix tables.'
        }
    )
    print("[OK] Loaded Course Assignments and Student Submissions")

    # 10. CAMPUS NOTICES
    notices_data = [
        ('Mid-Semester Examination Schedule for Autumn 2026', 'All 5th Semester B.Tech students are hereby informed that Mid-Semester written examinations will commence from 20th October. Detailed hall tickets will be uploaded to student portals next week.', 'Examination', today, today + timedelta(days=30), admin_user),
        ('Annual HackCollegiate 2026 Registration Open', 'The Department of CSE is organizing a 36-hour National Hackathon on Web Systems and Cloud Platforms. Form teams of 3 to 4 members. Prizes worth ₹1,00,000 to be won!', 'Event', today - timedelta(days=2), today + timedelta(days=20), User.objects.get(username='pramod.pal')),
        ('Central Library Extended Reading Hours Notice', 'In view of upcoming examinations, the Central University Library will remain open until 10:00 PM on all weekdays and Saturdays starting Monday.', 'Academic', today - timedelta(days=4), today + timedelta(days=45), admin_user),
        ('Puja Vacation & Autumn Semester Recess', 'The college campus and administrative offices will observe the institutional Autumn and Durga Puja vacation break from 15th to 25th October 2026.', 'Holiday', today - timedelta(days=5), today + timedelta(days=25), admin_user),
    ]
    for title, desc, cat, pdate, edate, author in notices_data:
        Notice.objects.get_or_create(
            title=title,
            defaults={'description': desc, 'category': cat, 'published_date': pdate, 'expiry_date': edate, 'created_by': author, 'is_active': True}
        )
    print("[OK] Loaded Campus Circulars & Notices")

    # 11. WEEKLY TIMETABLE SLOTS (Semester 5 B.Tech CSE)
    from datetime import time
    timetable_data = [
        ('Monday', time(9, 0), time(10, 0), subject_objs['CS501'], teacher_objs['pramod.pal'], 'Room 401, Academic Block'),
        ('Monday', time(10, 0), time(11, 0), subject_objs['CS502'], teacher_objs['ratul.majumdar'], 'Room 401, Academic Block'),
        ('Monday', time(11, 0), time(12, 0), subject_objs['CS503'], teacher_objs['kousik.roy'], 'Room 401, Academic Block'),
        ('Monday', time(13, 0), time(15, 0), subject_objs['CS501'], teacher_objs['pramod.pal'], 'Software Systems Lab 2'),

        ('Tuesday', time(9, 0), time(10, 0), subject_objs['CS504'], teacher_objs['dibyendu.mukherjee'], 'Room 402, Academic Block'),
        ('Tuesday', time(10, 0), time(11, 0), subject_objs['CS505'], teacher_objs['rakhi.das'], 'Room 402, Academic Block'),
        ('Tuesday', time(11, 0), time(12, 0), subject_objs['CS502'], teacher_objs['ratul.majumdar'], 'Room 402, Academic Block'),

        ('Wednesday', time(9, 0), time(10, 0), subject_objs['CS503'], teacher_objs['kousik.roy'], 'Room 401, Academic Block'),
        ('Wednesday', time(10, 0), time(11, 0), subject_objs['CS501'], teacher_objs['pramod.pal'], 'Room 401, Academic Block'),
        ('Wednesday', time(13, 0), time(15, 0), subject_objs['CS502'], teacher_objs['ratul.majumdar'], 'Operating Systems Lab 1'),

        ('Thursday', time(9, 0), time(10, 0), subject_objs['CS505'], teacher_objs['rakhi.das'], 'Room 401, Academic Block'),
        ('Thursday', time(10, 0), time(11, 0), subject_objs['CS504'], teacher_objs['dibyendu.mukherjee'], 'Room 401, Academic Block'),

        ('Friday', time(9, 0), time(10, 0), subject_objs['CS502'], teacher_objs['ratul.majumdar'], 'Room 401, Academic Block'),
        ('Friday', time(10, 0), time(11, 0), subject_objs['CS503'], teacher_objs['kousik.roy'], 'Room 401, Academic Block'),
        ('Friday', time(11, 0), time(12, 0), subject_objs['CS501'], teacher_objs['pramod.pal'], 'Room 401, Academic Block'),
    ]
    for day, stime, etime, subj, tch, room in timetable_data:
        TimetableSlot.objects.get_or_create(
            course=course_cse,
            semester=5,
            day=day,
            start_time=stime,
            end_time=etime,
            subject=subj,
            defaults={'department': dept_objs['CSE'], 'teacher': tch, 'room_number': room}
        )
    print(f"[OK] Loaded {len(timetable_data)} Weekly Class Timetable Slots")

    # 12. INSTITUTIONAL FEES
    fee_count = 0
    if student_objs:
        fee_entries = [
            (0, '2024-2025', 5, Decimal('48000.00'), Decimal('48000.00'), today + timedelta(days=40), 'Full semester tuition fee received via Net Banking Ref #9812401'),
            (1, '2024-2025', 5, Decimal('48000.00'), Decimal('48000.00'), today + timedelta(days=40), 'Full semester tuition fee cleared'),
            (2, '2024-2025', 5, Decimal('48000.00'), Decimal('25000.00'), today + timedelta(days=15), '1st Installment received; 2nd installment due before exam'),
            (3, '2024-2025', 5, Decimal('48000.00'), Decimal('48000.00'), today + timedelta(days=40), 'Payment verified'),
            (4, '2024-2025', 5, Decimal('48000.00'), Decimal('0.00'), today + timedelta(days=5), 'Pending semester fee statement issued'),
            (5, '2024-2025', 5, Decimal('48000.00'), Decimal('20000.00'), today + timedelta(days=10), 'Partial scholarship adjustment pending'),
            (6, '2024-2025', 5, Decimal('48000.00'), Decimal('48000.00'), today + timedelta(days=40), 'Paid in full'),
        ]
        for sidx, yr, sem, tot, pd, ddate, rem in fee_entries:
            if sidx < len(student_objs):
                stu = student_objs[sidx]
                Fee.objects.get_or_create(
                    student=stu,
                    academic_year=yr,
                    semester=sem,
                    defaults={'total_fee': tot, 'paid_amount': pd, 'due_date': ddate, 'remarks': rem}
                )
                fee_count += 1
    print(f"[OK] Loaded {fee_count} Student Fee Statements")

    print("\n=======================================================")
    print("BCET PORTAL ACCESS & USER INPUT REGISTRATION:")
    print("-------------------------------------------------------")
    print("All roles (Student, Faculty/Teacher, Admin) are User Input Sections:")
    print("- Registration Portal: http://127.0.0.1:8000/register/")
    print("  * Student: Self-register with Roll numbers & custom chosen password")
    print("  * Faculty: Register / claim faculty profile & set custom chosen password")
    print("  * Admin: Register admin account with institutional key & custom chosen password")
    print("- Password Management: http://127.0.0.1:8000/set-password/")
    print("- Login Portal: http://127.0.0.1:8000/login/")
    print("  * Multi-identifier login (Email, Roll No, Faculty ID, or Username + chosen password)")
    print("=======================================================\n")

if __name__ == '__main__':
    populate()
