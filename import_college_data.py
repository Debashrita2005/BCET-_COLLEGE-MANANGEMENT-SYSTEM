import os
import sys
from decimal import Decimal
from datetime import time, date

# Set up Django environment
sys.path.insert(0, r"c:\Users\manda\Desktop\college  project")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "college_management.settings")

import django
django.setup()

from django.db import transaction
from django.contrib.auth import get_user_model
from academics.models import Department, Course, Subject
from teachers.models import Teacher
from timetable.models import TimetableSlot

User = get_user_model()

def run_import():
    print("=" * 70)
    print("STARTING SAFE COLLEGE CURRICULUM & TIMETABLE DATA IMPORT")
    print("=" * 70)

    stats = {
        "depts_created": 0,
        "depts_existing": 0,
        "courses_created": 0,
        "courses_existing": 0,
        "teachers_created": 0,
        "teachers_existing": 0,
        "subjects_created": 0,
        "subjects_existing": 0,
        "timetable_created": 0,
        "timetable_existing": 0,
    }

    with transaction.atomic():
        # -------------------------------------------------------------
        # 1. DEPARTMENTS
        # -------------------------------------------------------------
        depts_data = [
            ("CSE", "Computer Science & Engineering", 2000),
            ("IT", "Information Technology", 2001),
            ("ECE", "Electronics & Communication Engineering", 2000),
            ("ME", "Mechanical Engineering", 2002),
            ("CE", "Civil Engineering", 2004),
            ("EE", "Electrical Engineering", 2003),
            ("BSH", "Basic Science & Humanities", 2000),
        ]

        dept_objs = {}
        for code, name, year in depts_data:
            dept, created = Department.objects.get_or_create(
                code=code,
                defaults={"name": name, "established_year": year, "description": f"Department of {name}"}
            )
            dept_objs[code] = dept
            if created:
                stats["depts_created"] += 1
                print(f"[+] Created Department: {name} ({code})")
            else:
                stats["depts_existing"] += 1

        # -------------------------------------------------------------
        # 2. COURSES
        # -------------------------------------------------------------
        courses_data = [
            ("BTECH-CSE", "B.Tech in Computer Science & Engineering", "CSE", 8),
            ("BTECH-AIML", "B.Tech in Artificial Intelligence & Machine Learning", "CSE", 8),
            ("BTECH-ME", "B.Tech in Mechanical Engineering", "ME", 8),
            ("BTECH-ECE", "B.Tech in Electronics & Communication Engineering", "ECE", 8),
            ("BTECH-IT", "B.Tech in Information Technology", "IT", 8),
            ("BTECH-EE", "B.Tech in Electrical Engineering", "EE", 8),
            ("BTECH-CE", "B.Tech in Civil Engineering", "CE", 8),
        ]

        course_objs = {}
        for c_code, c_name, d_code, sems in courses_data:
            course, created = Course.objects.get_or_create(
                code=c_code,
                defaults={"name": c_name, "department": dept_objs[d_code], "total_semesters": sems}
            )
            course_objs[c_code] = course
            if created:
                stats["courses_created"] += 1
                print(f"[+] Created Course: {c_name} ({c_code})")
            else:
                stats["courses_existing"] += 1

        # -------------------------------------------------------------
        # 3. FACULTY / TEACHERS (From Timetable & Syllabus)
        # -------------------------------------------------------------
        # (Initials/Code, Full Name, Dept Code, Designation, Email, TeacherID)
        teachers_data = [
            # Mechanical Engineering
            ("SG(ME)", "Prof. Subhasis Ghosh", "ME", "Assistant Professor", "s.ghosh@bcet.edu", "TCH_ME_SG"),
            ("MG(ME)", "Dr. Milan Ganguly", "ME", "Associate Professor", "m.ganguly@bcet.edu", "TCH_ME_MG"),
            ("GKP(ME)", "Prof. G. K. Pandey", "ME", "Professor", "gk.pandey@bcet.edu", "TCH_ME_GKP"),
            ("AR(ME)", "Prof. Amit Ray", "ME", "Assistant Professor", "a.ray@bcet.edu", "TCH_ME_AR"),
            ("SM(ME)", "Prof. Sougata Mukherjee", "ME", "Assistant Professor", "s.mukherjee@bcet.edu", "TCH_ME_SM"),
            ("HSM(ME)", "Prof. H. S. Mishra", "ME", "Associate Professor", "hs.mishra@bcet.edu", "TCH_ME_HSM"),
            ("DP(ME)", "Prof. D. Paul", "ME", "Assistant Professor", "d.paul@bcet.edu", "TCH_ME_DP"),
            ("DAR(ME)", "Prof. D. A. Roy", "ME", "Assistant Professor", "da.roy@bcet.edu", "TCH_ME_DAR"),
            # AI & ML
            ("TC(AIML)", "Tiyasha Chatterjee", "CSE", "Assistant Professor", "tiyasha@college.edu", "TCH202401"), # Existing
            ("AB(AIML)", "Prof. A. Bhattacharya", "CSE", "Assistant Professor", "a.bhattacharya@bcet.edu", "TCH_AI_AB"),
            ("AM(AIML)", "Prof. Anirban Mitra", "CSE", "Assistant Professor", "a.mitra@bcet.edu", "TCH_AI_AM"),
            ("SKHC(AIML)", "Prof. S. K. H. Choudhury", "CSE", "Associate Professor", "skh.choudhury@bcet.edu", "TCH_AI_SKHC"),
            ("IM(AIML)", "Prof. Indranil Mandal", "CSE", "Assistant Professor", "i.mandal@bcet.edu", "TCH_AI_IM"),
            # Computer Science & Engineering
            ("SD(CS)", "Prof. S. Dutta", "CSE", "Assistant Professor", "s.dutta@bcet.edu", "TCH_CS_SD"),
            ("MD(CS)", "Prof. M. Das", "CSE", "Associate Professor", "m.das@bcet.edu", "TCH_CS_MD"),
            ("AMK(CS)", "Prof. A. M. Karmakar", "CSE", "Assistant Professor", "am.karmakar@bcet.edu", "TCH_CS_AMK"),
            ("SBK(CS)", "Prof. S. B. Kundu", "CSE", "Assistant Professor", "sb.kundu@bcet.edu", "TCH_CS_SBK"),
            ("RKM(CS)", "Prof. R. K. Mandal", "CSE", "Professor", "rk.mandal@bcet.edu", "TCH_CS_RKM"),
            ("RDB(CS)", "Prof. R. D. Biswas", "CSE", "Assistant Professor", "rd.biswas@bcet.edu", "TCH_CS_RDB"),
            ("AC(CS)", "Prof. A. Chatterjee", "CSE", "Assistant Professor", "a.chatterjee@bcet.edu", "TCH_CS_AC"),
            ("OJ(CS)", "Prof. O. Jha", "CSE", "Assistant Professor", "o.jha@bcet.edu", "TCH_CS_OJ"),
            ("SKM(CS)", "Prof. S. K. Mahato", "CSE", "Assistant Professor", "sk.mahato@bcet.edu", "TCH_CS_SKM"),
            ("PPP(CS)", "Prof. P. P. Paul", "CSE", "Associate Professor", "pp.paul@bcet.edu", "TCH_CS_PPP"),
            ("BR(CS)", "Prof. B. Roy", "CSE", "Assistant Professor", "b.roy@bcet.edu", "TCH_CS_BR"),
            ("SAR(CS)", "Prof. S. A. Rahman", "CSE", "Assistant Professor", "sa.rahman@bcet.edu", "TCH_CS_SAR"),
            ("RR(CS)", "Prof. R. Roy", "CSE", "Assistant Professor", "r.roy@bcet.edu", "TCH_CS_RR"),
            ("AK(CS)", "Prof. A. Kumar", "CSE", "Assistant Professor", "a.kumar@bcet.edu", "TCH_CS_AK"),
            ("PC(CS)", "Prof. P. Chakraborty", "CSE", "Assistant Professor", "p.chakraborty@bcet.edu", "TCH_CS_PC"),
            ("SHD(CS)", "Prof. S. H. Dey", "CSE", "Assistant Professor", "sh.dey@bcet.edu", "TCH_CS_SHD"),
            ("MM(CS)", "Prof. M. Mukherjee", "CSE", "Assistant Professor", "m.mukherjee@bcet.edu", "TCH_CS_MM"),
            ("SP(CS)", "Prof. S. Paul", "CSE", "Assistant Professor", "s.paul@bcet.edu", "TCH_CS_SP"),
            ("SG(CS)", "Prof. S. Guha", "CSE", "Assistant Professor", "s.guha@bcet.edu", "TCH_CS_SG"),
            ("BM(CS)", "Prof. B. Mukherjee", "CSE", "Assistant Professor", "b.mukherjee@bcet.edu", "TCH_CS_BM"),
            # ECE & IT
            ("VPR(ECE)", "Prof. V. P. Rao", "ECE", "Associate Professor", "vp.rao@bcet.edu", "TCH_EC_VPR"),
            ("SMR(ECE)", "Prof. S. M. Roy", "ECE", "Assistant Professor", "sm.roy@bcet.edu", "TCH_EC_SMR"),
            ("GCD(ECE)", "Prof. G. C. Das", "ECE", "Associate Professor", "gc.das@bcet.edu", "TCH_EC_GCD"),
            ("SP(ECE)", "Prof. S. Pal", "ECE", "Assistant Professor", "s.pal@bcet.edu", "TCH_EC_SP"),
            ("KA(ECE)", "Prof. K. Ali", "ECE", "Assistant Professor", "k.ali@bcet.edu", "TCH_EC_KA"),
            ("KK(IT)", "Prof. K. Kundu", "IT", "Assistant Professor", "k.kundu@bcet.edu", "TCH_IT_KK"),
            ("DD(IT)", "Prof. D. Dey", "IT", "Assistant Professor", "d.dey@bcet.edu", "TCH_IT_DD"),
            ("STM(IT)", "Prof. S. T. Mallick", "IT", "Assistant Professor", "st.mallick@bcet.edu", "TCH_IT_STM"),
            # Basic Science & Humanities
            ("NB(CHEM)", "Dr. N. Banerjee", "BSH", "Associate Professor", "n.banerjee@bcet.edu", "TCH_BS_NB"),
            ("RG(MATH)", "Dr. R. Ghosh", "BSH", "Associate Professor", "r.ghosh@bcet.edu", "TCH_BS_RG"),
            ("PKS(M)", "Dr. P. K. Singh", "BSH", "Associate Professor", "pk.singh@bcet.edu", "TCH_BS_PKS"),
            ("SD(M)", "Dr. S. Dey", "BSH", "Associate Professor", "s.dey@bcet.edu", "TCH_BS_SD"),
            ("PK(BA)", "Prof. P. Kar", "BSH", "Assistant Professor", "p.kar@bcet.edu", "TCH_BS_PK"),
            ("BA(M)", "Prof. B. Acharya", "BSH", "Assistant Professor", "b.acharya@bcet.edu", "TCH_BS_BA"),
            ("NF(BA)", "Prof. N. Fazal", "BSH", "Assistant Professor", "n.fazal@bcet.edu", "TCH_BS_NF"),
            ("NF-2", "Prof. N. Firdaus", "BSH", "Assistant Professor", "n.firdaus@bcet.edu", "TCH_BS_NF2"),
            ("NF", "Prof. N. Fatima", "BSH", "Assistant Professor", "n.fatima@bcet.edu", "TCH_BS_NF3"),
            ("SSB(ENG)", "Prof. S. S. Bose", "BSH", "Assistant Professor", "ss.bose@bcet.edu", "TCH_BS_SSB"),
            ("AA(E)", "Prof. A. Agarwal", "BSH", "Assistant Professor", "a.agarwal@bcet.edu", "TCH_BS_AA"),
        ]

        teacher_map = {} # Maps code/initials to Teacher instance

        # First, register any existing teachers by teacher_id or name
        for t in Teacher.objects.all():
            if t.teacher_id == "TCH202401":
                teacher_map["TC(AIML)"] = t
                teacher_map["TC"] = t
            elif t.teacher_id == "TCH202402":
                teacher_map["DM"] = t
            elif t.teacher_id == "TCH202403":
                teacher_map["SB"] = t
            elif t.teacher_id == "TCH202404":
                teacher_map["AS"] = t
            teacher_map[t.teacher_id] = t

        for init_code, full_name, d_code, desig, email, tch_id in teachers_data:
            if init_code in teacher_map:
                stats["teachers_existing"] += 1
                continue

            existing_tch = Teacher.objects.filter(teacher_id=tch_id).first()
            if existing_tch:
                teacher_map[init_code] = existing_tch
                stats["teachers_existing"] += 1
                continue

            # Create User and Teacher
            username = tch_id.lower()
            names = full_name.split()
            first_name = names[0]
            last_name = " ".join(names[1:]) if len(names) > 1 else ""

            user, u_created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "email": email,
                    "role": "TEACHER",
                    "is_staff": True,
                }
            )
            if u_created:
                user.set_password("Bcet@Faculty2024")
                user.save()

            tch = Teacher.objects.create(
                user=user,
                teacher_id=tch_id,
                department=dept_objs[d_code],
                designation=desig,
                qualification="M.Tech / Ph.D",
                office_room=f"{d_code} Faculty Block"
            )
            teacher_map[init_code] = tch
            stats["teachers_created"] += 1
            print(f"[+] Created Teacher: {full_name} ({tch_id}) -> {d_code}")

        # -------------------------------------------------------------
        # 4. SUBJECTS (From the 3 Syllabus Documents)
        # -------------------------------------------------------------
        # Format: (CourseCode, DeptCode, Semester, SubjectCode, SubjectName, Type, Credits, TeacherInitialsKey)
        subjects_catalog = [
            # ==========================================
            # B.TECH CSE (Sem 1 to 8)
            # ==========================================
            # Sem 1
            ("BTECH-CSE", "CSE", 1, "BS-M101", "Mathematics – IA", "Theory", Decimal("4.0"), "RG(MATH)"),
            ("BTECH-CSE", "CSE", 1, "BS-PH101", "Physics-I", "Theory", Decimal("4.0"), None),
            ("BTECH-CSE", "CSE", 1, "ES-EE101", "Basic Electrical Engineering", "Theory", Decimal("4.0"), None),
            ("BTECH-CSE", "CSE", 1, "BS-PH191", "Physics-I Laboratory", "Practical", Decimal("1.5"), None),
            ("BTECH-CSE", "CSE", 1, "ES-EE191", "Basic Electrical Engineering Lab", "Practical", Decimal("1.0"), None),
            ("BTECH-CSE", "CSE", 1, "ES-ME192", "Workshop", "Practical", Decimal("3.0"), "AR(ME)"),
            # Sem 2
            ("BTECH-CSE", "CSE", 2, "BS-CH201", "Chemistry-I", "Theory", Decimal("4.0"), "NB(CHEM)"),
            ("BTECH-CSE", "CSE", 2, "BS-M201", "Mathematics – IIA", "Theory", Decimal("4.0"), "SD(M)"),
            ("BTECH-CSE", "CSE", 2, "ES-CS201", "Programming for Problem Solving", "Theory", Decimal("4.0"), "SD(CS)"),
            ("BTECH-CSE", "CSE", 2, "HM-HU201", "English", "Theory", Decimal("2.0"), "SSB(ENG)"),
            ("BTECH-CSE", "CSE", 2, "BS-CH291", "Chemistry-I Laboratory", "Practical", Decimal("1.5"), "NB(CHEM)"),
            ("BTECH-CSE", "CSE", 2, "ES-CS291", "Programming for Problem Solving Lab", "Practical", Decimal("2.0"), "SD(CS)"),
            ("BTECH-CSE", "CSE", 2, "ES-ME291", "Engineering Graphics & Design", "Practical", Decimal("3.0"), "AR(ME)"),
            ("BTECH-CSE", "CSE", 2, "HM-HU291", "Language Laboratory", "Practical", Decimal("1.0"), "SSB(ENG)"),
            # Sem 3
            ("BTECH-CSE", "CSE", 3, "ESC301", "Analog and Digital Electronics", "Theory", Decimal("3.0"), "SMR(ECE)"),
            ("BTECH-CSE", "CSE", 3, "PCC-CS301", "Data Structure & Algorithms", "Theory", Decimal("3.0"), "SD(CS)"),
            ("BTECH-CSE", "CSE", 3, "PCC-CS302", "Computer Organisation", "Theory", Decimal("3.0"), "MD(CS)"),
            ("BTECH-CSE", "CSE", 3, "BSC301", "Mathematics-III", "Theory", Decimal("2.0"), "SD(M)"),
            ("BTECH-CSE", "CSE", 3, "HSMC-301", "Economics for Engineers (Humanities-II)", "Theory", Decimal("3.0"), "PK(BA)"),
            ("BTECH-CSE", "CSE", 3, "ESC391", "Analog and Digital Electronics Lab", "Practical", Decimal("2.0"), "SMR(ECE)"),
            ("BTECH-CSE", "CSE", 3, "PCC-CS391", "Data Structure & Algorithm Lab", "Practical", Decimal("2.0"), "SD(CS)"),
            ("BTECH-CSE", "CSE", 3, "PCC-CS392", "Computer Organization Lab", "Practical", Decimal("2.0"), "MD(CS)"),
            ("BTECH-CSE", "CSE", 3, "PCC-CS393", "IT Workshop (Python)", "Practical", Decimal("2.0"), "AMK(CS)"),
            # Sem 4
            ("BTECH-CSE", "CSE", 4, "PCC-CS401", "Discrete Mathematics", "Theory", Decimal("4.0"), "PKS(M)"),
            ("BTECH-CSE", "CSE", 4, "PCC-CS402", "Computer Architecture", "Theory", Decimal("3.0"), "MD(CS)"),
            ("BTECH-CSE", "CSE", 4, "PCC-CS403", "Formal Language & Automata Theory", "Theory", Decimal("3.0"), "RKM(CS)"),
            ("BTECH-CSE", "CSE", 4, "PCC-CS404", "Design and Analysis of Algorithms", "Theory", Decimal("3.0"), "SBK(CS)"),
            ("BTECH-CSE", "CSE", 4, "BSC401", "Biology", "Theory", Decimal("3.0"), "NB(CHEM)"),
            ("BTECH-CSE", "CSE", 4, "MC-401", "Environmental Sciences", "Mandatory", Decimal("0.0"), "AA(E)"),
            ("BTECH-CSE", "CSE", 4, "PCC-CS492", "Computer Architecture Lab", "Practical", Decimal("2.0"), "MD(CS)"),
            ("BTECH-CSE", "CSE", 4, "PCC-CS494", "Design & Analysis Algorithm Lab", "Practical", Decimal("2.0"), "SBK(CS)"),
            # Sem 5 (Note: Existing sample CS501-CS505 kept untouched; these are official MAKAUT courses)
            ("BTECH-CSE", "CSE", 5, "ESC501", "Software Engineering", "Theory", Decimal("3.0"), "BR(CS)"),
            ("BTECH-CSE", "CSE", 5, "PCC-CS501", "Compiler Design", "Theory", Decimal("3.0"), "AMK(CS)"),
            ("BTECH-CSE", "CSE", 5, "PCC-CS502", "Operating Systems", "Theory", Decimal("3.0"), "RKM(CS)"),
            ("BTECH-CSE", "CSE", 5, "PCC-CS503", "Object Oriented Programming", "Theory", Decimal("3.0"), "OJ(CS)"),
            ("BTECH-CSE", "CSE", 5, "HSMC-501", "Introduction to Industrial Management", "Theory", Decimal("3.0"), "NF(BA)"),
            ("BTECH-CSE", "CSE", 5, "PEC-IT501B", "Artificial Intelligence", "Theory", Decimal("3.0"), "RR(CS)"),
            ("BTECH-CSE", "CSE", 5, "MC-CS501", "Constitution of India", "Mandatory", Decimal("0.0"), "AA(E)"),
            ("BTECH-CSE", "CSE", 5, "ESC591", "Software Engineering Lab", "Practical", Decimal("2.0"), "BR(CS)"),
            ("BTECH-CSE", "CSE", 5, "PCC-CS592", "Operating System Lab", "Practical", Decimal("2.0"), "RKM(CS)"),
            ("BTECH-CSE", "CSE", 5, "PCC-CS593", "Object Oriented Programming Lab", "Practical", Decimal("2.0"), "OJ(CS)"),
            # Sem 6
            ("BTECH-CSE", "CSE", 6, "PCC-CS601", "Database Management Systems", "Theory", Decimal("3.0"), "AC(CS)"),
            ("BTECH-CSE", "CSE", 6, "PCC-CS602", "Computer Networks", "Theory", Decimal("3.0"), "SKM(CS)"),
            ("BTECH-CSE", "CSE", 6, "PEC-IT601B", "Distributed Systems", "Theory", Decimal("3.0"), "PPP(CS)"),
            ("BTECH-CSE", "CSE", 6, "PEC-IT601D", "Image Processing", "Theory", Decimal("3.0"), "SAR(CS)"),
            ("BTECH-CSE", "CSE", 6, "PEC-IT602D", "Pattern Recognition", "Theory", Decimal("3.0"), "RR(CS)"),
            ("BTECH-CSE", "CSE", 6, "OEC-IT601A", "Numerical Methods", "Theory", Decimal("3.0"), "SD(M)"),
            ("BTECH-CSE", "CSE", 6, "PROJ-CS601", "Research Methodology", "Theory", Decimal("3.0"), "RKM(CS)"),
            ("BTECH-CSE", "CSE", 6, "PCC-CS691", "Database Management System Lab", "Practical", Decimal("2.0"), "AC(CS)"),
            ("BTECH-CSE", "CSE", 6, "PCC-CS692", "Computer Networks Lab", "Practical", Decimal("2.0"), "SKM(CS)"),
            # Sem 7
            ("BTECH-CSE", "CSE", 7, "PEC-CS701E", "Machine Learning", "Theory", Decimal("3.0"), "PPP(CS)"),
            ("BTECH-CSE", "CSE", 7, "PEC-CS702B", "Soft Computing", "Theory", Decimal("3.0"), "RR(CS)"),
            ("BTECH-CSE", "CSE", 7, "PEC-CS702C", "Adhoc – Sensor Network", "Theory", Decimal("3.0"), "AK(CS)"),
            ("BTECH-CSE", "CSE", 7, "OEC-CS701A", "Operation Research", "Theory", Decimal("3.0"), "PK(BA)"),
            ("BTECH-CSE", "CSE", 7, "OEC-CS701B", "Multimedia Technology", "Theory", Decimal("3.0"), "SG(CS)"),
            ("BTECH-CSE", "CSE", 7, "HSMC-701", "Project Management and Entrepreneurship", "Theory", Decimal("3.0"), "MM(CS)"),
            ("BTECH-CSE", "CSE", 7, "PROJ-CS781", "Project-II", "Sessional", Decimal("6.0"), "RKM(CS)"),
            # Sem 8
            ("BTECH-CSE", "CSE", 8, "PEC-CS801B", "Cryptography and Network Security", "Theory", Decimal("3.0"), "PC(CS)"),
            ("BTECH-CSE", "CSE", 8, "PEC-CS801E", "Internet of Things", "Theory", Decimal("3.0"), "SHD(CS)"),
            ("BTECH-CSE", "CSE", 8, "OEC-CS801A", "Big Data Analytics", "Theory", Decimal("3.0"), "AMK(CS)"),
            ("BTECH-CSE", "CSE", 8, "OEC-CS801C", "Mobile Computing", "Theory", Decimal("3.0"), "OJ(CS)"),
            ("BTECH-CSE", "CSE", 8, "OEC-CS802A", "E-Commerce & ERP", "Theory", Decimal("3.0"), "MM(CS)"),
            ("BTECH-CSE", "CSE", 8, "PROJ-CS881", "Project-III", "Sessional", Decimal("6.0"), "PPP(CS)"),

            # ==========================================
            # B.TECH ARTIFICIAL INTELLIGENCE (Sem 3 to 8)
            # ==========================================
            # Sem 3
            ("BTECH-AIML", "CSE", 3, "ESC301", "Analog and Digital Electronics", "Theory", Decimal("3.0"), "SMR(ECE)"),
            ("BTECH-AIML", "CSE", 3, "PCC-CS301", "Data Structure & Algorithms", "Theory", Decimal("3.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 3, "PCC-CS302", "Computer Organization", "Theory", Decimal("3.0"), "AM(AIML)"),
            ("BTECH-AIML", "CSE", 3, "BSC-AI301", "Discrete Mathematics", "Theory", Decimal("2.0"), "PKS(M)"),
            ("BTECH-AIML", "CSE", 3, "HSMC-301", "Economics for Engineers (Humanities-II)", "Theory", Decimal("3.0"), "NF"),
            ("BTECH-AIML", "CSE", 3, "PCC-CS391", "Data Structure & Algorithms Lab", "Practical", Decimal("2.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 3, "ESC391", "Analog and Digital Electronics Lab", "Practical", Decimal("2.0"), "DD(IT)"),
            ("BTECH-AIML", "CSE", 3, "PCC-CS392", "Computer Organization Lab", "Practical", Decimal("2.0"), "GCD(ECE)"),
            ("BTECH-AIML", "CSE", 3, "PCC-CS393", "IT Workshop (Python I)", "Practical", Decimal("2.0"), "SKHC(AIML)"),
            # Sem 4
            ("BTECH-AIML", "CSE", 4, "PCC-AI401", "Artificial Intelligence", "Theory", Decimal("3.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 4, "PCC-AI402", "Optimization Techniques", "Theory", Decimal("3.0"), "AM(AIML)"),
            ("BTECH-AIML", "CSE", 4, "PCC-CS403", "Formal Language & Automata Theory", "Theory", Decimal("3.0"), "SKHC(AIML)"),
            ("BTECH-AIML", "CSE", 4, "PCC-CS404", "Design and Analysis of Algorithm", "Theory", Decimal("3.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 4, "BSC-401", "Biology", "Theory", Decimal("2.0"), "NB(CHEM)"),
            ("BTECH-AIML", "CSE", 4, "MC-401", "Environmental Science", "Mandatory", Decimal("2.0"), "AA(E)"),
            ("BTECH-AIML", "CSE", 4, "PCC-AI491", "Artificial Intelligence Lab", "Practical", Decimal("2.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 4, "PCC-CS494", "Design and Analysis of Algorithm Lab", "Practical", Decimal("2.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 4, "PCC-AI492", "Python II / R Programming Language Lab", "Practical", Decimal("2.0"), "SKHC(AIML)"),
            # Sem 5
            ("BTECH-AIML", "CSE", 5, "PCC-AI501", "Probability and Statistics", "Theory", Decimal("3.0"), "STM(IT)"),
            ("BTECH-AIML", "CSE", 5, "PCC-CS502", "Operating System", "Theory", Decimal("3.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 5, "PCC-CS503", "Object Oriented Programming", "Theory", Decimal("3.0"), "SKHC(AIML)"),
            ("BTECH-AIML", "CSE", 5, "PCC-AI502", "Machine Learning", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-AIML", "CSE", 5, "HSMC501", "Introduction to Industrial Management", "Theory", Decimal("2.0"), "BA(M)"),
            ("BTECH-AIML", "CSE", 5, "PEC-AI501A", "Cloud Computing", "Theory", Decimal("3.0"), "AM(AIML)"),
            ("BTECH-AIML", "CSE", 5, "PEC-AI501B", "Internet of Things", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-AIML", "CSE", 5, "PEC-AI501C", "Graph Theory", "Theory", Decimal("3.0"), "PKS(M)"),
            ("BTECH-AIML", "CSE", 5, "PCC-CS592", "Operating System Lab", "Practical", Decimal("2.0"), "TC(AIML)"),
            ("BTECH-AIML", "CSE", 5, "PCC-CS593", "Object Oriented Programming Lab", "Practical", Decimal("2.0"), "SKHC(AIML)"),
            ("BTECH-AIML", "CSE", 5, "PCC-AI592", "Machine Learning Lab", "Practical", Decimal("2.0"), "TC(AIML)"),
            # Sem 6
            ("BTECH-AIML", "CSE", 6, "PCC-AI601", "Database Management Systems", "Theory", Decimal("2.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PCC-AI602", "Deep Learning", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PCC-AI603", "Soft Computing", "Theory", Decimal("3.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PCC-CS602", "Computer Networks", "Theory", Decimal("3.0"), "SKHC(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PEC-AI601A", "Big Data Analytics", "Theory", Decimal("3.0"), "AM(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PEC-AI601B", "Data Mining", "Theory", Decimal("3.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PEC-AI601C", "Game Theory", "Theory", Decimal("3.0"), "PKS(M)"),
            ("BTECH-AIML", "CSE", 6, "OEC-AI601A", "Human Computer Interaction", "Theory", Decimal("3.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 6, "OEC-AI601B", "Cryptography and Network Security", "Theory", Decimal("3.0"), "SKHC(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PCC-AI691", "Database Management System Lab", "Practical", Decimal("2.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PCC-AI693", "Soft Computing Lab", "Practical", Decimal("2.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 6, "PCC-CS692", "Computer Networks Lab", "Practical", Decimal("2.0"), "SKHC(AIML)"),
            # Sem 7
            ("BTECH-AIML", "CSE", 7, "PEC-AI701A", "Computer Graphics", "Theory", Decimal("3.0"), "SKHC(AIML)"),
            ("BTECH-AIML", "CSE", 7, "PEC-AI701B", "Computer Vision", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-AIML", "CSE", 7, "PEC-AI701C", "Quantum Computing", "Theory", Decimal("3.0"), "AM(AIML)"),
            ("BTECH-AIML", "CSE", 7, "PEC-AI701D", "Multi Agent Intelligent System", "Theory", Decimal("3.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 7, "PEC-AI702A", "Robotics", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-AIML", "CSE", 7, "PEC-AI702B", "Information Theory and Coding", "Theory", Decimal("3.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 7, "PEC-AI702D", "Digital Signal Processing", "Theory", Decimal("3.0"), "SMR(ECE)"),
            ("BTECH-AIML", "CSE", 7, "OEC-AI701A", "Social Network Analysis", "Theory", Decimal("3.0"), "IM(AIML)"),
            ("BTECH-AIML", "CSE", 7, "OEC-AI701B", "Bioinformatics", "Theory", Decimal("3.0"), "NB(CHEM)"),
            ("BTECH-AIML", "CSE", 7, "OEC-AI701C", "E-commerce and ERP", "Theory", Decimal("3.0"), "MM(CS)"),
            ("BTECH-AIML", "CSE", 7, "HSMC701", "Project Management and Entrepreneurship", "Theory", Decimal("2.0"), "AM(AIML)"),
            ("BTECH-AIML", "CSE", 7, "PROJ-AI781", "Project I", "Sessional", Decimal("6.0"), "TC(AIML)"),
            # Sem 8
            ("BTECH-AIML", "CSE", 8, "PEC-AI801A", "Natural Language Processing", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-AIML", "CSE", 8, "PEC-AI801B", "Cyber Law and Ethics", "Theory", Decimal("3.0"), "BA(M)"),
            ("BTECH-AIML", "CSE", 8, "PEC-AI801C", "Mobile Computing", "Theory", Decimal("3.0"), "AM(AIML)"),
            ("BTECH-AIML", "CSE", 8, "OEC-AI801A", "Economic Policies in India", "Theory", Decimal("3.0"), "PK(BA)"),
            ("BTECH-AIML", "CSE", 8, "OEC-AI801B", "Microelectronics and VLSI Design", "Theory", Decimal("3.0"), "GCD(ECE)"),
            ("BTECH-AIML", "CSE", 8, "OEC-AI801C", "Software Engineering", "Theory", Decimal("3.0"), "SKHC(AIML)"),
            ("BTECH-AIML", "CSE", 8, "OEC-AI802A", "Human Resource Development & Org. Behaviour", "Theory", Decimal("3.0"), "NF"),
            ("BTECH-AIML", "CSE", 8, "OEC-AI802B", "Research Methodology", "Theory", Decimal("3.0"), "AB(AIML)"),
            ("BTECH-AIML", "CSE", 8, "OEC-AI802C", "Soft Skill & Interpersonal Communication", "Theory", Decimal("3.0"), "SSB(ENG)"),
            ("BTECH-AIML", "CSE", 8, "PROJ-AI881", "Project II & Dissertation", "Sessional", Decimal("6.0"), "TC(AIML)"),

            # ==========================================
            # B.TECH MECHANICAL ENGINEERING (Sem 3 to 8)
            # ==========================================
            # Sem 3
            ("BTECH-ME", "ME", 3, "BS-BIO301", "Biology", "Theory", Decimal("2.0"), "NB(CHEM)"),
            ("BTECH-ME", "ME", 3, "ES-ECE301", "Basic Electronics Engineering", "Theory", Decimal("3.0"), "VPR(ECE)"),
            ("BTECH-ME", "ME", 3, "ES-ME301", "Engineering Mechanics", "Theory", Decimal("4.0"), "SG(ME)"),
            ("BTECH-ME", "ME", 3, "PC-ME301", "Thermodynamics", "Theory", Decimal("4.0"), "MG(ME)"),
            ("BTECH-ME", "ME", 3, "PC-ME302", "Manufacturing Processes", "Theory", Decimal("4.0"), "AR(ME)"),
            ("BTECH-ME", "ME", 3, "PC-ME391", "Practice of Manufacturing Processes", "Practical", Decimal("2.0"), "AR(ME)"),
            # Sem 4
            ("BTECH-ME", "ME", 4, "ES-ME401", "Materials Engineering", "Theory", Decimal("3.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 4, "PC-ME401", "Applied Thermodynamics", "Theory", Decimal("4.0"), "MG(ME)"),
            ("BTECH-ME", "ME", 4, "PC-ME402", "Fluid Mechanics & Fluid Machines", "Theory", Decimal("4.0"), "SG(ME)"),
            ("BTECH-ME", "ME", 4, "PC-ME403", "Strength of Materials", "Theory", Decimal("4.0"), "SM(ME)"),
            ("BTECH-ME", "ME", 4, "PC-ME404", "Metrology & Instrumentation", "Theory", Decimal("3.0"), "AR(ME)"),
            ("BTECH-ME", "ME", 4, "PC-ME491", "Practice of Mfg. Processes & System Lab", "Practical", Decimal("2.0"), "DP(ME)"),
            ("BTECH-ME", "ME", 4, "PC-ME492", "Machine Drawing I", "Practical", Decimal("2.0"), "HSM(ME)"),
            ("BTECH-ME", "ME", 4, "MC-481(ME)", "Environmental Science", "Sessional", Decimal("0.0"), "AA(E)"),
            # Sem 5
            ("BTECH-ME", "ME", 5, "PC-ME501", "Heat Transfer", "Theory", Decimal("4.0"), "MG(ME)"),
            ("BTECH-ME", "ME", 5, "PC-ME502", "Solid Mechanics", "Theory", Decimal("4.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 5, "PC-ME503", "Kinematics and Theory of Machines", "Theory", Decimal("4.0"), "SM(ME)"),
            ("BTECH-ME", "ME", 5, "HM-HU501", "Humanities I - Effective Technical Comm.", "Theory", Decimal("3.0"), "SSB(ENG)"),
            ("BTECH-ME", "ME", 5, "MC-501", "Constitution of India", "Mandatory", Decimal("0.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 5, "PC-ME591", "Mechanical Engineering Lab (Thermal) I", "Practical", Decimal("1.5"), "SG(ME)"),
            ("BTECH-ME", "ME", 5, "PC-ME592", "Mechanical Engineering Lab II (Design)", "Practical", Decimal("2.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 5, "PW-ME581", "Project-I (Summer Internship)", "Sessional", Decimal("1.0"), "SM(ME)"),
            # Sem 6
            ("BTECH-ME", "ME", 6, "PC-ME601", "Manufacturing Technology", "Theory", Decimal("4.0"), "AR(ME)"),
            ("BTECH-ME", "ME", 6, "PC-ME602", "Design of Machine Elements", "Theory", Decimal("4.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 6, "PE-ME601A", "IC Engines and Gas Turbines", "Theory", Decimal("3.0"), "MG(ME)"),
            ("BTECH-ME", "ME", 6, "PE-ME602C", "Turbomachinery", "Theory", Decimal("3.0"), "SG(ME)"),
            ("BTECH-ME", "ME", 6, "PE-ME602G", "Mechatronics", "Theory", Decimal("3.0"), "SM(ME)"),
            ("BTECH-ME", "ME", 6, "PC-ME691", "Mechanical Engineering Lab II (Design)", "Practical", Decimal("2.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 6, "PW-ME681", "Project-II (Summer Internship)", "Sessional", Decimal("1.0"), "SM(ME)"),
            # Sem 7
            ("BTECH-ME", "ME", 7, "PC-ME701", "Advanced Manufacturing Technology", "Theory", Decimal("3.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 7, "PE-ME701H", "Advanced Welding Technology", "Theory", Decimal("3.0"), "AR(ME)"),
            ("BTECH-ME", "ME", 7, "PE-ME701A", "Automobile Engineering", "Theory", Decimal("3.0"), "AR(ME)"),
            ("BTECH-ME", "ME", 7, "PE-ME702J", "CAD/CAM", "Theory", Decimal("3.0"), "HSM(ME)"),
            ("BTECH-ME", "ME", 7, "PE-ME702E", "Selection and Testing of Materials", "Theory", Decimal("3.0"), "HSM(ME)"),
            ("BTECH-ME", "ME", 7, "OE-ME701H", "Machine Learning", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-ME", "ME", 7, "OE-ME701I", "Water Resource Engineering", "Theory", Decimal("3.0"), "DAR(ME)"),
            ("BTECH-ME", "ME", 7, "PC-ME791", "Mechanical Engineering Lab III (Mfg.)", "Practical", Decimal("2.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 7, "PW-ME781", "Project III", "Sessional", Decimal("4.0"), "HSM(ME)"),
            # Sem 8
            ("BTECH-ME", "ME", 8, "HM-HU701", "Economics for Engineers", "Theory", Decimal("3.0"), "NF-2"),
            ("BTECH-ME", "ME", 8, "PE-ME801A", "Analysis and Perf. of Fluid Machines", "Theory", Decimal("3.0"), "SG(ME)"),
            ("BTECH-ME", "ME", 8, "PE-ME801B", "Power Plant Engineering", "Theory", Decimal("3.0"), "MG(ME)"),
            ("BTECH-ME", "ME", 8, "PE-ME802I", "Maintenance Engineering", "Theory", Decimal("3.0"), "GKP(ME)"),
            ("BTECH-ME", "ME", 8, "PE-ME802F", "3D Printing and Design", "Theory", Decimal("3.0"), "AR(ME)"),
            ("BTECH-ME", "ME", 8, "OE-ME801D", "Industrial Pollution and Control", "Theory", Decimal("3.0"), "DAR(ME)"),
            ("BTECH-ME", "ME", 8, "OE-ME801F", "Waste to Energy: An Overview", "Theory", Decimal("3.0"), "MG(ME)"),
            ("BTECH-ME", "ME", 8, "OE-ME802L", "Data Sciences", "Theory", Decimal("3.0"), "TC(AIML)"),
            ("BTECH-ME", "ME", 8, "OE-ME802G", "Automation and Control", "Theory", Decimal("3.0"), "SM(ME)"),
            ("BTECH-ME", "ME", 8, "PW-ME881", "Project-IV", "Sessional", Decimal("6.0"), "HSM(ME)"),
            ("BTECH-ME", "ME", 8, "PW-ME882", "Comprehensive Viva-Voce", "Sessional", Decimal("1.0"), "GKP(ME)"),
        ]

        subject_objs = {} # Map (course_code, subj_code) -> Subject instance

        for c_code, d_code, sem, s_code, s_name, s_type, creds, tch_key in subjects_catalog:
            course = course_objs[c_code]
            dept = dept_objs[d_code]
            tch_instance = teacher_map.get(tch_key) if tch_key else None

            subj, created = Subject.objects.get_or_create(
                course=course,
                code=s_code,
                defaults={
                    "name": s_name,
                    "department": dept,
                    "semester": sem,
                    "credits": creds,
                    "subject_type": s_type,
                    "teacher": tch_instance,
                }
            )

            # If existing but teacher is unassigned and we now have teacher, safely update
            if not created and not subj.teacher and tch_instance:
                subj.teacher = tch_instance
                subj.subject_type = s_type
                subj.credits = creds
                subj.save()

            subject_objs[(c_code, s_code)] = subj

            if created:
                stats["subjects_created"] += 1
            else:
                stats["subjects_existing"] += 1

        print(f"[i] Subjects Catalog Processed: {stats['subjects_created']} created, {stats['subjects_existing']} existing/preserved.")

        # -------------------------------------------------------------
        # 5. TIMETABLE SLOTS (BCET Active Timetable Odd Semesters)
        # -------------------------------------------------------------
        # (CourseCode, DeptCode, Semester, Day, StartTime, EndTime, SubjectCode, RoomNumber)
        # Periods:
        # P1: 09:30 - 10:25
        # P2: 10:25 - 11:20
        # P3: 11:20 - 12:15
        # P4: 12:15 - 13:10
        # Recess: 13:10 - 14:00
        # P5: 14:00 - 14:55
        # P6: 14:55 - 15:50
        # P7: 15:50 - 16:45
        # P8: 16:45 - 17:20

        p1_s, p1_e = time(9, 30), time(10, 25)
        p2_s, p2_e = time(10, 25), time(11, 20)
        p3_s, p3_e = time(11, 20), time(12, 15)
        p4_s, p4_e = time(12, 15), time(13, 10)
        p5_s, p5_e = time(14, 0), time(14, 55)
        p6_s, p6_e = time(14, 55), time(15, 50)
        p7_s, p7_e = time(15, 50), time(16, 45)
        lab_afternoon_s, lab_afternoon_e = time(14, 0), time(16, 45) # 3-period lab block

        timetable_slots_data = [
            # ---------------------------------------------------------
            # MECHANICAL ENGINEERING (ME)
            # ---------------------------------------------------------
            # 3rd Sem (Room: LH-225)
            ("BTECH-ME", "ME", 3, "Monday", p1_s, p1_e, "ES-ME301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Monday", p2_s, p2_e, "PC-ME301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Monday", p3_s, p3_e, "PC-ME302", "LH-225"),
            ("BTECH-ME", "ME", 3, "Monday", lab_afternoon_s, lab_afternoon_e, "PC-ME391", "Workshop Block"),

            ("BTECH-ME", "ME", 3, "Tuesday", p1_s, p1_e, "ES-ECE301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Tuesday", p2_s, p2_e, "ES-ME301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Tuesday", p3_s, p3_e, "BS-BIO301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Tuesday", p5_s, p5_e, "PC-ME301", "LH-225"),

            ("BTECH-ME", "ME", 3, "Wednesday", p1_s, p1_e, "PC-ME302", "LH-225"),
            ("BTECH-ME", "ME", 3, "Wednesday", p2_s, p2_e, "ES-ECE301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Wednesday", p3_s, p3_e, "ES-ME301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Wednesday", p5_s, p5_e, "BS-BIO301", "LH-225"),

            ("BTECH-ME", "ME", 3, "Thursday", p1_s, p1_e, "PC-ME301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Thursday", p2_s, p2_e, "PC-ME302", "LH-225"),
            ("BTECH-ME", "ME", 3, "Thursday", p3_s, p3_e, "ES-ECE301", "LH-225"),

            ("BTECH-ME", "ME", 3, "Friday", p1_s, p1_e, "ES-ME301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Friday", p2_s, p2_e, "PC-ME301", "LH-225"),
            ("BTECH-ME", "ME", 3, "Friday", p3_s, p3_e, "PC-ME302", "LH-225"),

            # 5th Sem (Room: DH-1)
            ("BTECH-ME", "ME", 5, "Monday", p1_s, p1_e, "PC-ME501", "DH-1"),
            ("BTECH-ME", "ME", 5, "Monday", p2_s, p2_e, "PC-ME502", "DH-1"),
            ("BTECH-ME", "ME", 5, "Monday", p3_s, p3_e, "PC-ME503", "DH-1"),
            ("BTECH-ME", "ME", 5, "Monday", lab_afternoon_s, lab_afternoon_e, "PC-ME591", "Thermal Lab"),

            ("BTECH-ME", "ME", 5, "Tuesday", p1_s, p1_e, "HM-HU501", "DH-1"),
            ("BTECH-ME", "ME", 5, "Tuesday", p2_s, p2_e, "PC-ME501", "DH-1"),
            ("BTECH-ME", "ME", 5, "Tuesday", p3_s, p3_e, "PC-ME502", "DH-1"),
            ("BTECH-ME", "ME", 5, "Tuesday", p5_s, p5_e, "MC-501", "DH-1"),

            ("BTECH-ME", "ME", 5, "Wednesday", p1_s, p1_e, "PC-ME503", "DH-1"),
            ("BTECH-ME", "ME", 5, "Wednesday", p2_s, p2_e, "HM-HU501", "DH-1"),
            ("BTECH-ME", "ME", 5, "Wednesday", lab_afternoon_s, lab_afternoon_e, "PC-ME592", "Design Lab"),

            ("BTECH-ME", "ME", 5, "Thursday", p1_s, p1_e, "PC-ME501", "DH-1"),
            ("BTECH-ME", "ME", 5, "Thursday", p2_s, p2_e, "PC-ME502", "DH-1"),
            ("BTECH-ME", "ME", 5, "Thursday", p3_s, p3_e, "PC-ME503", "DH-1"),
            ("BTECH-ME", "ME", 5, "Thursday", p5_s, p5_e, "PW-ME581", "DH-1"),

            ("BTECH-ME", "ME", 5, "Friday", p1_s, p1_e, "HM-HU501", "DH-1"),
            ("BTECH-ME", "ME", 5, "Friday", p2_s, p2_e, "PC-ME501", "DH-1"),
            ("BTECH-ME", "ME", 5, "Friday", p3_s, p3_e, "PC-ME502", "DH-1"),

            # 7th Sem (Room: DH-2)
            ("BTECH-ME", "ME", 7, "Monday", p1_s, p1_e, "PC-ME701", "DH-2"),
            ("BTECH-ME", "ME", 7, "Monday", p2_s, p2_e, "PE-ME701A", "DH-2"),
            ("BTECH-ME", "ME", 7, "Monday", p3_s, p3_e, "PE-ME702J", "DH-2"),
            ("BTECH-ME", "ME", 7, "Monday", lab_afternoon_s, lab_afternoon_e, "PC-ME791", "Manufacturing Lab"),

            ("BTECH-ME", "ME", 7, "Tuesday", p1_s, p1_e, "HM-HU701", "DH-2"),
            ("BTECH-ME", "ME", 7, "Tuesday", p2_s, p2_e, "OE-ME701H", "DH-2"),
            ("BTECH-ME", "ME", 7, "Tuesday", p3_s, p3_e, "PC-ME701", "DH-2"),

            ("BTECH-ME", "ME", 7, "Wednesday", p1_s, p1_e, "PE-ME701A", "DH-2"),
            ("BTECH-ME", "ME", 7, "Wednesday", p2_s, p2_e, "PE-ME702J", "DH-2"),
            ("BTECH-ME", "ME", 7, "Wednesday", lab_afternoon_s, lab_afternoon_e, "PW-ME781", "DH-2"),

            ("BTECH-ME", "ME", 7, "Thursday", p1_s, p1_e, "HM-HU701", "DH-2"),
            ("BTECH-ME", "ME", 7, "Thursday", p2_s, p2_e, "OE-ME701H", "DH-2"),
            ("BTECH-ME", "ME", 7, "Thursday", p3_s, p3_e, "PC-ME701", "DH-2"),

            ("BTECH-ME", "ME", 7, "Friday", p1_s, p1_e, "PE-ME701A", "DH-2"),
            ("BTECH-ME", "ME", 7, "Friday", p2_s, p2_e, "PE-ME702J", "DH-2"),

            # ---------------------------------------------------------
            # ARTIFICIAL INTELLIGENCE & MACHINE LEARNING (AI)
            # ---------------------------------------------------------
            # 3rd Sem (Room: LH-131)
            ("BTECH-AIML", "CSE", 3, "Monday", p1_s, p1_e, "BSC-AI301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Monday", p2_s, p2_e, "PCC-CS301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Monday", p3_s, p3_e, "ESC301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Monday", lab_afternoon_s, lab_afternoon_e, "PCC-CS391", "Lab-11"),

            ("BTECH-AIML", "CSE", 3, "Tuesday", p1_s, p1_e, "PCC-CS302", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Tuesday", p2_s, p2_e, "HSMC-301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Tuesday", p3_s, p3_e, "BSC-AI301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Tuesday", lab_afternoon_s, lab_afternoon_e, "ESC391", "Digital Electronics Lab"),

            ("BTECH-AIML", "CSE", 3, "Wednesday", p1_s, p1_e, "PCC-CS301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Wednesday", p2_s, p2_e, "ESC301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Wednesday", p3_s, p3_e, "PCC-CS302", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Wednesday", lab_afternoon_s, lab_afternoon_e, "PCC-CS392", "ECE Hardware Lab"),

            ("BTECH-AIML", "CSE", 3, "Thursday", p1_s, p1_e, "HSMC-301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Thursday", p2_s, p2_e, "BSC-AI301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Thursday", p3_s, p3_e, "PCC-CS301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Thursday", lab_afternoon_s, lab_afternoon_e, "PCC-CS393", "Lab-11 (Python)"),

            ("BTECH-AIML", "CSE", 3, "Friday", p1_s, p1_e, "ESC301", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Friday", p2_s, p2_e, "PCC-CS302", "LH-131"),
            ("BTECH-AIML", "CSE", 3, "Friday", p3_s, p3_e, "HSMC-301", "LH-131"),

            # 5th Sem (Room: LH-137)
            ("BTECH-AIML", "CSE", 5, "Monday", p1_s, p1_e, "PCC-AI501", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Monday", p2_s, p2_e, "PCC-AI502", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Monday", p3_s, p3_e, "PCC-CS502", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Monday", lab_afternoon_s, lab_afternoon_e, "PCC-AI592", "Lab-11 (ML Lab)"),

            ("BTECH-AIML", "CSE", 5, "Tuesday", p1_s, p1_e, "PCC-CS503", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Tuesday", p2_s, p2_e, "HSMC501", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Tuesday", p3_s, p3_e, "PEC-AI501B", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Tuesday", lab_afternoon_s, lab_afternoon_e, "PCC-CS592", "Lab-11 (OS Lab)"),

            ("BTECH-AIML", "CSE", 5, "Wednesday", p1_s, p1_e, "PCC-AI501", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Wednesday", p2_s, p2_e, "PCC-AI502", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Wednesday", p3_s, p3_e, "PCC-CS502", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Wednesday", lab_afternoon_s, lab_afternoon_e, "PCC-CS593", "Lab-11 (OOP Lab)"),

            ("BTECH-AIML", "CSE", 5, "Thursday", p1_s, p1_e, "PCC-CS503", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Thursday", p2_s, p2_e, "HSMC501", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Thursday", p3_s, p3_e, "PEC-AI501B", "LH-137"),

            ("BTECH-AIML", "CSE", 5, "Friday", p1_s, p1_e, "PCC-AI501", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Friday", p2_s, p2_e, "PCC-AI502", "LH-137"),
            ("BTECH-AIML", "CSE", 5, "Friday", p3_s, p3_e, "PCC-CS502", "LH-137"),

            # 7th Sem (Room: LH-533)
            ("BTECH-AIML", "CSE", 7, "Monday", p1_s, p1_e, "OEC-AI701A", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Monday", p2_s, p2_e, "PEC-AI702A", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Monday", p3_s, p3_e, "HSMC701", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Monday", lab_afternoon_s, lab_afternoon_e, "PROJ-AI781", "LH-533 (Project)"),

            ("BTECH-AIML", "CSE", 7, "Tuesday", p1_s, p1_e, "PEC-AI701A", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Tuesday", p2_s, p2_e, "OEC-AI701A", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Tuesday", p3_s, p3_e, "PEC-AI702A", "LH-533"),

            ("BTECH-AIML", "CSE", 7, "Wednesday", p1_s, p1_e, "HSMC701", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Wednesday", p2_s, p2_e, "PEC-AI701A", "LH-533"),

            ("BTECH-AIML", "CSE", 7, "Thursday", p1_s, p1_e, "OEC-AI701A", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Thursday", p2_s, p2_e, "PEC-AI702A", "LH-533"),

            ("BTECH-AIML", "CSE", 7, "Friday", p1_s, p1_e, "HSMC701", "LH-533"),
            ("BTECH-AIML", "CSE", 7, "Friday", p2_s, p2_e, "PEC-AI701A", "LH-533"),

            # ---------------------------------------------------------
            # COMPUTER SCIENCE & ENGINEERING (CSE)
            # ---------------------------------------------------------
            # 3rd Sem (Room: LH-111)
            ("BTECH-CSE", "CSE", 3, "Monday", p1_s, p1_e, "PCC-CS301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Monday", p2_s, p2_e, "PCC-CS302", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Monday", p3_s, p3_e, "BSC301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Monday", lab_afternoon_s, lab_afternoon_e, "PCC-CS391", "Software Lab 1"),

            ("BTECH-CSE", "CSE", 3, "Tuesday", p1_s, p1_e, "ESC301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Tuesday", p2_s, p2_e, "HSMC-301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Tuesday", p3_s, p3_e, "PCC-CS301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Tuesday", lab_afternoon_s, lab_afternoon_e, "ESC391", "Digital Electronics Lab"),

            ("BTECH-CSE", "CSE", 3, "Wednesday", p1_s, p1_e, "PCC-CS302", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Wednesday", p2_s, p2_e, "BSC301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Wednesday", p3_s, p3_e, "ESC301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Wednesday", lab_afternoon_s, lab_afternoon_e, "PCC-CS392", "Hardware Lab"),

            ("BTECH-CSE", "CSE", 3, "Thursday", p1_s, p1_e, "HSMC-301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Thursday", p2_s, p2_e, "PCC-CS301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Thursday", p3_s, p3_e, "PCC-CS302", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Thursday", lab_afternoon_s, lab_afternoon_e, "PCC-CS393", "Software Lab 2"),

            ("BTECH-CSE", "CSE", 3, "Friday", p1_s, p1_e, "BSC301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Friday", p2_s, p2_e, "ESC301", "LH-111"),
            ("BTECH-CSE", "CSE", 3, "Friday", p3_s, p3_e, "HSMC-301", "LH-111"),

            # 5th Sem (Room: LH-124)
            ("BTECH-CSE", "CSE", 5, "Monday", p1_s, p1_e, "PCC-CS501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Monday", p2_s, p2_e, "PCC-CS502", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Monday", p3_s, p3_e, "PCC-CS503", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Monday", lab_afternoon_s, lab_afternoon_e, "PCC-CS592", "Software Lab 3"),

            ("BTECH-CSE", "CSE", 5, "Tuesday", p1_s, p1_e, "ESC501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Tuesday", p2_s, p2_e, "PEC-IT501B", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Tuesday", p3_s, p3_e, "HSMC-501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Tuesday", lab_afternoon_s, lab_afternoon_e, "PCC-CS593", "Software Lab 4"),

            ("BTECH-CSE", "CSE", 5, "Wednesday", p1_s, p1_e, "MC-CS501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Wednesday", p2_s, p2_e, "PCC-CS501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Wednesday", p3_s, p3_e, "PCC-CS502", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Wednesday", lab_afternoon_s, lab_afternoon_e, "ESC591", "Software Lab 2"),

            ("BTECH-CSE", "CSE", 5, "Thursday", p1_s, p1_e, "PCC-CS503", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Thursday", p2_s, p2_e, "ESC501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Thursday", p3_s, p3_e, "PEC-IT501B", "LH-124"),

            ("BTECH-CSE", "CSE", 5, "Friday", p1_s, p1_e, "HSMC-501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Friday", p2_s, p2_e, "PCC-CS501", "LH-124"),
            ("BTECH-CSE", "CSE", 5, "Friday", p3_s, p3_e, "PCC-CS502", "LH-124"),

            # 7th Sem (Room: LH-133)
            ("BTECH-CSE", "CSE", 7, "Monday", p1_s, p1_e, "PEC-CS702A", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Monday", p2_s, p2_e, "PEC-CS701E", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Monday", p3_s, p3_e, "OEC-CS701B", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Monday", lab_afternoon_s, lab_afternoon_e, "PROJ-CS781", "Project Lab"),

            ("BTECH-CSE", "CSE", 7, "Tuesday", p1_s, p1_e, "HSMC-701", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Tuesday", p2_s, p2_e, "PEC-CS702A", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Tuesday", p3_s, p3_e, "PEC-CS701E", "LH-133"),

            ("BTECH-CSE", "CSE", 7, "Wednesday", p1_s, p1_e, "OEC-CS701B", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Wednesday", p2_s, p2_e, "HSMC-701", "LH-133"),

            ("BTECH-CSE", "CSE", 7, "Thursday", p1_s, p1_e, "PEC-CS702A", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Thursday", p2_s, p2_e, "PEC-CS701E", "LH-133"),

            ("BTECH-CSE", "CSE", 7, "Friday", p1_s, p1_e, "OEC-CS701B", "LH-133"),
            ("BTECH-CSE", "CSE", 7, "Friday", p2_s, p2_e, "HSMC-701", "LH-133"),
        ]

        for c_code, d_code, sem, day, s_time, e_time, subj_code, room in timetable_slots_data:
            course = course_objs[c_code]
            dept = dept_objs[d_code]
            subj = subject_objs.get((c_code, subj_code))
            if not subj:
                # Try finding in database
                subj = Subject.objects.filter(course=course, code=subj_code).first()
            if not subj:
                print(f"[!] Warning: Subject {subj_code} for {c_code} not found, skipping slot.")
                continue

            teacher = subj.teacher

            slot, created = TimetableSlot.objects.get_or_create(
                department=dept,
                course=course,
                semester=sem,
                day=day,
                start_time=s_time,
                end_time=e_time,
                subject=subj,
                defaults={
                    "teacher": teacher,
                    "room_number": room,
                }
            )

            if created:
                stats["timetable_created"] += 1
            else:
                stats["timetable_existing"] += 1

        print(f"[i] Timetable Slots Processed: {stats['timetable_created']} created, {stats['timetable_existing']} existing/preserved.")

    print("\n" + "=" * 70)
    print("IMPORT COMPLETE - SUMMARY:")
    print(f"  Departments : {stats['depts_created']} created, {stats['depts_existing']} existing")
    print(f"  Courses     : {stats['courses_created']} created, {stats['courses_existing']} existing")
    print(f"  Teachers    : {stats['teachers_created']} created, {stats['teachers_existing']} existing")
    print(f"  Subjects    : {stats['subjects_created']} created, {stats['subjects_existing']} existing")
    print(f"  Timetable   : {stats['timetable_created']} created, {stats['timetable_existing']} existing")
    print("=" * 70)

if __name__ == "__main__":
    run_import()
