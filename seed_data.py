from datetime import date
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from workshops.models import Registration, Workshop


class Command(BaseCommand):
    help = "Populate demonstration workshops, sample registrations, and an admin user."

    def handle(self, *args, **options):
        workshops_data = [
            {
                "workshop_code": "PY101",
                "title": "Python Foundations for Beginners",
                "description": (
                    "Learn Python syntax, data structures, functions, file handling, "
                    "and clean problem-solving through guided exercises."
                ),
                "duration": "4 weeks",
                "venue": "Online",
                "scheduled_date": date(2027, 1, 15),
                "registration_open": True,
            },
            {
                "workshop_code": "PY201",
                "title": "Python Web Development with Django",
                "description": (
                    "Build database-backed web applications using Django models, forms, "
                    "templates, views, and the Django admin interface."
                ),
                "duration": "6 weeks",
                "venue": "Room 302, Tech Innovation Hub",
                "scheduled_date": date(2027, 1, 22),
                "registration_open": True,
            },
            {
                "workshop_code": "WEB110",
                "title": "Modern HTML & CSS Layout Lab",
                "description": (
                    "Master semantic HTML5, responsive CSS Grid, Flexbox, and accessible "
                    "form design for production web interfaces."
                ),
                "duration": "12 hours",
                "venue": "Online",
                "scheduled_date": date(2027, 1, 29),
                "registration_open": True,
            },
            {
                "workshop_code": "PY305",
                "title": "Python Automation & Web Scraping",
                "description": (
                    "Automate repetitive workflows, parse structured HTML responsibly, "
                    "and export clean CSV and JSON datasets."
                ),
                "duration": "3 weeks",
                "venue": "Online",
                "scheduled_date": date(2027, 2, 5),
                "registration_open": True,
            },
            {
                "workshop_code": "SEC210",
                "title": "Web Application Security Essentials",
                "description": (
                    "Explore OWASP Top 10 risks, CSRF protection, input validation, "
                    "and secure session handling in web applications."
                ),
                "duration": "16 hours",
                "venue": "Lab B, Cyber Security Center",
                "scheduled_date": date(2027, 2, 12),
                "registration_open": True,
            },
            {
                "workshop_code": "SQL105",
                "title": "Relational Databases & SQLite Mastery",
                "description": (
                    "Design normalized relational schemas, foreign key constraints, "
                    "indexes, and analytical SQL queries."
                ),
                "duration": "10 hours",
                "venue": "Online",
                "scheduled_date": date(2027, 2, 19),
                "registration_open": True,
            },
            {
                "workshop_code": "PY401",
                "title": "Python Data Analysis & Visualization",
                "description": (
                    "Clean tabular datasets, perform exploratory analysis, and communicate "
                    "insights with Python data tools."
                ),
                "duration": "4 weeks",
                "venue": "Room 204, Data Science Wing",
                "scheduled_date": date(2027, 2, 26),
                "registration_open": True,
            },
            {
                "workshop_code": "DEV150",
                "title": "Git Workflows & Cloud Deployment",
                "description": (
                    "Practical branching strategies, pull-request reviews, environment "
                    "configuration, and deployment checklists."
                ),
                "duration": "8 hours",
                "venue": "Auditorium A",
                "scheduled_date": date(2027, 1, 10),
                "registration_open": False,
            },
        ]

        created_workshops = {}
        for item in workshops_data:
            obj, _ = Workshop.objects.update_or_create(
                workshop_code=item["workshop_code"],
                defaults=item,
            )
            created_workshops[obj.workshop_code] = obj

        sample_registrations = [
            {
                "registration_id": "REG-A7C9D2F1",
                "full_name": "Maya Lin",
                "email": "maya.lin@example.com",
                "phone": "+1-555-0101",
                "workshop": created_workshops["PY101"],
                "message": "Looking forward to strengthening my Python basics.",
                "status": Registration.STATUS_PENDING,
            },
            {
                "registration_id": "REG-B4E8120C",
                "full_name": "Daniel Brooks",
                "email": "daniel.brooks@example.com",
                "phone": "+1-555-0148",
                "workshop": created_workshops["PY201"],
                "message": "Excited to build full-stack Django projects.",
                "status": Registration.STATUS_CONFIRMED,
            },
            {
                "registration_id": "REG-C9F03A55",
                "full_name": "Priya Nair",
                "email": "priya.nair@example.com",
                "phone": "+1-555-0173",
                "workshop": created_workshops["DEV150"],
                "message": "Schedule conflict came up; requesting cancellation.",
                "status": Registration.STATUS_CANCELLED,
            },
        ]

        for reg in sample_registrations:
            Registration.objects.update_or_create(
                registration_id=reg["registration_id"],
                defaults=reg,
            )

        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin123")
            self.stdout.write(self.style.SUCCESS("Created superuser: admin / admin123"))

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {Workshop.objects.count()} workshops and "
                f"{Registration.objects.count()} registrations."
            )
        )
