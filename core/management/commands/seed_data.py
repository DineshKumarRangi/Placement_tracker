from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Goal, Project, StudentProfile, User
from companies.models import Application, ApplicationStageHistory, Company, InterviewRound
from interviews.models import MockInterview, Resume, ResumeChecklist
from planner.models import StudySession, StudyTask
from preparation.models import (
    AptitudeCategory,
    AptitudeLog,
    CuratedProblem,
    Problem,
    RevisionRecord,
    SQLQuestion,
    SubjectProgress,
    Topic,
)
from resources.models import Announcement, Resource


class Command(BaseCommand):
    help = 'Seed development data for PrepTrack (topics, categories, demo accounts, and sample records).'

    def handle(self, *args, **options):
        today = timezone.localdate()

        # 1. Admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@preptrack.local',
                'first_name': 'Placement',
                'last_name': 'Coordinator',
                'role': User.ROLE_ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('admin1234')
            admin_user.save()

        # 2. Demo Students
        student1, s1_created = User.objects.get_or_create(
            username='aarav',
            defaults={
                'email': 'aarav@college.edu',
                'first_name': 'Aarav',
                'last_name': 'Sharma',
                'role': User.ROLE_STUDENT,
            },
        )
        if s1_created:
            student1.set_password('student1234')
            student1.save()
        StudentProfile.objects.get_or_create(
            user=student1,
            defaults={
                'college': 'National Institute of Technology',
                'branch': 'Computer Science',
                'graduation_year': 2027,
                'cgpa': 8.65,
                'technical_skills': 'Python, Django, C++, SQL, Data Structures, Git',
                'target_job_roles': 'SDE-1, Backend Engineer',
                'target_companies': 'Atlassian, Razorpay, Google',
                'weekly_study_hours_target': 24,
            },
        )

        student2, s2_created = User.objects.get_or_create(
            username='priya',
            defaults={
                'email': 'priya@college.edu',
                'first_name': 'Priya',
                'last_name': 'Nair',
                'role': User.ROLE_STUDENT,
            },
        )
        if s2_created:
            student2.set_password('student1234')
            student2.save()
        StudentProfile.objects.get_or_create(
            user=student2,
            defaults={
                'college': 'National Institute of Technology',
                'branch': 'Information Technology',
                'graduation_year': 2027,
                'cgpa': 8.90,
                'technical_skills': 'Java, Spring Boot, SQL, System Design',
                'target_job_roles': 'Software Engineer',
                'target_companies': 'Microsoft, Amazon',
                'weekly_study_hours_target': 20,
            },
        )

        # 3. DSA Topics
        dsa_names = [
            'Arrays & Hashing',
            'Two Pointers & Sliding Window',
            'Binary Search',
            'Linked Lists & Stacks',
            'Trees & BST',
            'Graphs & Shortest Path',
            'Dynamic Programming',
            'Greedy & Intervals',
        ]
        dsa_topics = {}
        for idx, name in enumerate(dsa_names, start=1):
            t, _ = Topic.objects.get_or_create(
                name=name,
                category=Topic.CATEGORY_DSA,
                parent_subject='',
                defaults={'order': idx},
            )
            dsa_topics[name] = t

        # 4. Core CS Subject Topics
        subject_map = {
            Topic.SUBJECT_OS: ['Process Scheduling', 'Deadlocks & Synchronization', 'Virtual Memory & Paging'],
            Topic.SUBJECT_DBMS: ['Normalization & ER Model', 'SQL Queries & Joins', 'Transactions & ACID'],
            Topic.SUBJECT_CN: ['OSI & TCP/IP Model', 'HTTP, DNS & TLS', 'Congestion Control'],
            Topic.SUBJECT_OOP: ['SOLID Principles', 'Polymorphism & Inheritance', 'Design Patterns'],
            Topic.SUBJECT_SE: ['SDLC & Agile', 'Testing & CI/CD'],
            Topic.SUBJECT_SD: ['Load Balancing & Caching', 'Database Sharding & Replication'],
        }
        subj_topics = []
        for subj_code, names in subject_map.items():
            for idx, name in enumerate(names, start=1):
                t, _ = Topic.objects.get_or_create(
                    name=name,
                    category=Topic.CATEGORY_SUBJECT,
                    parent_subject=subj_code,
                    defaults={'order': idx},
                )
                subj_topics.append(t)

        # 5. Aptitude Categories
        apt_names = ['Quantitative Aptitude', 'Logical Reasoning', 'Verbal Ability', 'Data Interpretation']
        apt_cats = {}
        for idx, name in enumerate(apt_names, start=1):
            c, _ = AptitudeCategory.objects.get_or_create(name=name, defaults={'order': idx})
            apt_cats[name] = c

        # 6. Curated Problems
        curated_list = [
            ('Two Sum', 'https://leetcode.com/problems/two-sum/', 'leetcode', 'Arrays & Hashing', 'easy'),
            ('Longest Substring Without Repeating Characters', 'https://leetcode.com/problems/longest-substring-without-repeating-characters/', 'leetcode', 'Two Pointers & Sliding Window', 'medium'),
            ('Course Schedule', 'https://leetcode.com/problems/course-schedule/', 'leetcode', 'Graphs & Shortest Path', 'medium'),
            ('Edit Distance', 'https://leetcode.com/problems/edit-distance/', 'leetcode', 'Dynamic Programming', 'hard'),
        ]
        for title, url, plat, tname, diff in curated_list:
            CuratedProblem.objects.get_or_create(
                url=url,
                defaults={
                    'title': title,
                    'platform': plat,
                    'topic': dsa_topics.get(tname),
                    'difficulty': diff,
                    'created_by': admin_user,
                },
            )

        # 7. Official Company Drives
        comp1, _ = Company.objects.get_or_create(
            name='Atlassian',
            job_role='Software Engineer (Grad)',
            is_official_drive=True,
            defaults={
                'package_ctc': '32 LPA',
                'location': 'Bengaluru',
                'application_deadline': today + timedelta(days=5),
                'drive_date': today + timedelta(days=12),
                'eligibility_criteria': 'CGPA >= 7.5, CSE/IT',
                'created_by': admin_user,
            },
        )
        comp2, _ = Company.objects.get_or_create(
            name='Razorpay',
            job_role='Backend Engineer Intern',
            is_official_drive=True,
            defaults={
                'package_ctc': '22 LPA',
                'location': 'Bengaluru',
                'application_deadline': today + timedelta(days=9),
                'drive_date': today + timedelta(days=18),
                'eligibility_criteria': 'CGPA >= 7.0, All Branches',
                'created_by': admin_user,
            },
        )

        # 8. Resources & Announcements
        Resource.objects.get_or_create(
            title='NeetCode 150 Roadmap',
            url='https://neetcode.io/roadmap',
            defaults={'category': Resource.CATEGORY_DSA, 'description': 'Structured DSA problem list by pattern.', 'created_by': admin_user},
        )
        Resource.objects.get_or_create(
            title='System Design Primer',
            url='https://github.com/donnemartin/system-design-primer',
            defaults={'category': Resource.CATEGORY_SYSTEM_DESIGN, 'description': 'Scalability and architecture fundamentals.', 'created_by': admin_user},
        )
        Announcement.objects.get_or_create(
            title='Atlassian Campus Drive Registrations Open',
            defaults={
                'content': 'Eligible 2027 batch students should apply before the deadline and ensure their active resume PDF is updated.',
                'priority': Announcement.PRIORITY_IMPORTANT,
                'created_by': admin_user,
            },
        )

        # 9. Sample data for student1 (Aarav) if empty
        if not Problem.objects.filter(student=student1).exists():
            sample_problems = [
                ('Two Sum', 'https://leetcode.com/problems/two-sum/', 'leetcode', 'Arrays & Hashing', 'easy', 'solved', today - timedelta(days=3), 15, False),
                ('3Sum', 'https://leetcode.com/problems/3sum/', 'leetcode', 'Two Pointers & Sliding Window', 'medium', 'solved', today - timedelta(days=2), 30, False),
                ('Binary Tree Level Order Traversal', 'https://leetcode.com/problems/binary-tree-level-order-traversal/', 'leetcode', 'Trees & BST', 'medium', 'solved', today - timedelta(days=1), 25, True),
                ('Coin Change', 'https://leetcode.com/problems/coin-change/', 'leetcode', 'Dynamic Programming', 'medium', 'needs_revision', today, 40, True),
                ('Median of Two Sorted Arrays', 'https://leetcode.com/problems/median-of-two-sorted-arrays/', 'leetcode', 'Binary Search', 'hard', 'solved', today, 50, False),
            ]
            for title, url, plat, tname, diff, st, dt, mins, rev in sample_problems:
                Problem.objects.create(
                    student=student1,
                    title=title,
                    url=url,
                    platform=plat,
                    topic=dsa_topics.get(tname),
                    difficulty=diff,
                    status=st,
                    date_solved=dt,
                    time_taken_minutes=mins,
                    needs_revision=rev,
                )

        if not SubjectProgress.objects.filter(student=student1).exists():
            for idx, t in enumerate(subj_topics[:6]):
                SubjectProgress.objects.create(
                    student=student1,
                    topic=t,
                    status=SubjectProgress.STATUS_COMPLETED if idx < 4 else SubjectProgress.STATUS_IN_PROGRESS,
                    confidence_rating=4 if idx < 4 else 2,
                )

        if not AptitudeLog.objects.filter(student=student1).exists():
            AptitudeLog.objects.create(
                student=student1,
                category=apt_cats['Quantitative Aptitude'],
                test_name='Quant Speed Drill #1',
                total_questions=25,
                correct_answers=20,
                time_taken_minutes=30,
                date=today - timedelta(days=4),
            )
            AptitudeLog.objects.create(
                student=student1,
                category=apt_cats['Logical Reasoning'],
                test_name='Logical Puzzles Set',
                total_questions=20,
                correct_answers=17,
                time_taken_minutes=22,
                date=today - timedelta(days=1),
            )

        if not Application.objects.filter(student=student1).exists():
            app1 = Application.objects.create(
                student=student1,
                company=comp1,
                status=Application.STATUS_OA,
                applied_date=today - timedelta(days=2),
                notes='Cleared resume screening.',
            )
            InterviewRound.objects.create(
                application=app1,
                round_type=InterviewRound.TYPE_OA,
                round_date=today + timedelta(days=3),
                result=InterviewRound.RESULT_PENDING,
                notes='90-min HackerRank coding round.',
            )
            Application.objects.create(
                student=student1,
                company=comp2,
                status=Application.STATUS_INTERESTED,
            )

        if not MockInterview.objects.filter(student=student1).exists():
            MockInterview.objects.create(
                student=student1,
                interview_type=MockInterview.TYPE_DSA,
                interview_date=today - timedelta(days=2),
                interviewer_name='Senior Mentor',
                topics_covered='Graphs, BFS/DFS, Time Complexity',
                feedback='Good problem breakdown; work on edge cases.',
                self_rating=4,
            )

        if not Goal.objects.filter(student=student1).exists():
            Goal.objects.create(
                student=student1,
                title='Complete 30 Graph & DP Problems',
                deadline=today + timedelta(days=6),
                priority=Goal.PRIORITY_HIGH,
                completion_percentage=65,
            )

        if not StudyTask.objects.filter(student=student1).exists():
            StudyTask.objects.create(
                student=student1,
                title='Revise OS Deadlocks & Semaphores',
                category=StudyTask.CATEGORY_SUBJECTS,
                task_date=today,
                duration_minutes=90,
                priority=StudyTask.PRIORITY_HIGH,
                is_completed=True,
            )
            StudyTask.objects.create(
                student=student1,
                title='Solve 2 Medium DP Problems',
                category=StudyTask.CATEGORY_DSA,
                task_date=today,
                duration_minutes=120,
                priority=StudyTask.PRIORITY_MEDIUM,
                is_completed=False,
            )

        # SQL Questions seed data
        if not SQLQuestion.objects.filter(student=student1).exists():
            sql_data = [
                ('Find Second Highest Salary', 'https://leetcode.com/problems/second-highest-salary/', SQLQuestion.TOPIC_SUBQUERIES, Problem.DIFFICULTY_MEDIUM, Problem.STATUS_SOLVED),
                ('Rank Scores', 'https://leetcode.com/problems/rank-scores/', SQLQuestion.TOPIC_WINDOW, Problem.DIFFICULTY_MEDIUM, Problem.STATUS_SOLVED),
                ('Department Highest Salary', 'https://leetcode.com/problems/department-highest-salary/', SQLQuestion.TOPIC_JOINS, Problem.DIFFICULTY_MEDIUM, Problem.STATUS_ATTEMPTED),
                ('Consecutive Numbers', 'https://leetcode.com/problems/consecutive-numbers/', SQLQuestion.TOPIC_CTE, Problem.DIFFICULTY_MEDIUM, Problem.STATUS_TODO),
            ]
            for title, url, topic, diff, status in sql_data:
                SQLQuestion.objects.create(
                    student=student1, title=title, url=url, topic=topic,
                    difficulty=diff, status=status,
                    date_solved=today - timedelta(days=1) if status == Problem.STATUS_SOLVED else None,
                )

        # Project Portfolio seed data
        if not Project.objects.filter(student=student1).exists():
            Project.objects.create(
                student=student1,
                title='PrepTrack – Placement Management Platform',
                tech_stack='Python, Django, SQLite, Tailwind CSS, Chart.js',
                description='A full-stack Django web application for managing placement preparation.',
                github_url='https://github.com/example/preptrack',
            )
            Project.objects.create(
                student=student1,
                title='URL Shortener API',
                tech_stack='Python, FastAPI, Redis, PostgreSQL',
                description='A high-performance URL shortener with analytics and rate limiting.',
                github_url='https://github.com/example/url-shortener',
            )

        # Study Sessions seed data
        if not StudySession.objects.filter(student=student1).exists():
            StudySession.objects.create(
                student=student1, subject='DSA', topic='Dynamic Programming - Knapsack',
                session_date=today, duration_minutes=90, is_completed=True,
            )
            StudySession.objects.create(
                student=student1, subject='Core CS', topic='OS Process Scheduling',
                session_date=today - timedelta(days=1), duration_minutes=60, is_completed=True,
            )

        # Mock interview with new fields
        if MockInterview.objects.filter(student=student1).exists():
            mi = MockInterview.objects.filter(student=student1).first()
            if not mi.performance_score:
                mi.performance_score = 72
                mi.outcome = MockInterview.OUTCOME_PASSED
                mi.strengths = 'Clear problem articulation, good time complexity analysis'
                mi.weaknesses = 'Edge case handling could improve'
                mi.save()

        # Resume seed data
        if not Resume.objects.filter(student=student1).exists():
            resume = Resume.objects.create(
                student=student1,
                version_name='SWE Internship Resume v2',
                version_number=2,
                file='resumes/sample_resume.pdf',
                is_active=True,
                notes='Updated with PrepTrack project',
            )
            ResumeChecklist.objects.create(
                resume=resume,
                contact_ready=True, education_ready=True, skills_ready=True,
                project_docs_ready=True, internship_ready=False,
                certifications_ready=False, achievements_ready=True,
                github_ready=True, linkedin_ready=True,
            )

        self.stdout.write(self.style.SUCCESS('PrepTrack seed data populated successfully!'))
        self.stdout.write('Admin login:   admin / admin1234')
        self.stdout.write('Student login: aarav / student1234  (or priya / student1234)')
