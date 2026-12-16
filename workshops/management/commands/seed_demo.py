from datetime import date

from django.core.management.base import BaseCommand

from workshops.models import Registration, Workshop

WORKSHOPS = [
    ("PY101", "Python Fundamentals", "4 weeks", "Online", date(2027, 1, 12), True,
     "A gentle start to programming with Python. You will learn variables, loops, functions "
     "and how to read and write files, finishing with a small command-line project."),
    ("PY201", "Python for Data Analysis", "6 weeks", "Room B-204, Main Campus", date(2027, 1, 26), True,
     "Work with real datasets using pandas and matplotlib. Topics include cleaning data, "
     "grouping, simple statistics and building clear charts."),
    ("PY301", "Advanced Python Automation", "12 hours", "Online", date(2027, 2, 9), True,
     "Automate boring tasks: file handling, web requests, scheduled scripts and sending "
     "email reports. Basic Python knowledge is expected."),
    ("PY401", "Python Web Development with Django", "8 weeks", "Innovation Lab", date(2027, 2, 23), True,
     "Build a complete database-backed website with Django: models, views, templates, forms "
     "and the admin site."),
    ("UX110", "UI/UX Design Basics", "3 weeks", "Design Studio 3", date(2027, 3, 2), True,
     "Learn the basics of user research, wireframing and prototyping, and how to give "
     "useful feedback on interface designs."),
    ("DB120", "SQL and Database Design", "10 hours", "Online", date(2027, 3, 16), True,
     "Design clean relational schemas and write queries with joins, grouping and subqueries "
     "using SQLite and PostgreSQL."),
    ("WEB150", "HTML and CSS Bootcamp", "2 weeks", "Room A-101, Main Campus", date(2027, 4, 6), False,
     "Hands-on introduction to semantic HTML, responsive layouts with Flexbox and Grid, and "
     "accessible styling. Registration for this batch is closed."),
    ("ML101", "Introduction to Machine Learning", "5 weeks", "Online", date(2027, 4, 20), True,
     "Understand the ideas behind supervised learning and train your first models with "
     "scikit-learn."),
]

REGISTRATIONS = [
    ("REG-A7C9D2F1", "Ayesha Rahman", "ayesha.rahman@example.com", "+8801700000001",
     "PY101", Registration.Status.PENDING, "I am a complete beginner."),
    ("REG-3B91E0C4", "Tanvir Ahmed", "tanvir.ahmed@example.com", "+8801700000002",
     "PY201", Registration.Status.CONFIRMED, "Looking forward to it."),
    ("REG-D45F8A17", "Mitu Sen", "mitu.sen@example.com", "+8801700000003",
     "DB120", Registration.Status.CANCELLED, "Sorry, I have a schedule clash."),
]


class Command(BaseCommand):
    help = "Create demonstration workshops and registrations (safe to run more than once)."

    def handle(self, *args, **options):
        for code, title, duration, venue, day, is_open, description in WORKSHOPS:
            Workshop.objects.update_or_create(
                code=code,
                defaults=dict(title=title, duration=duration, venue=venue,
                              scheduled_date=day, registration_open=is_open,
                              description=description),
            )
        for reg_id, name, email, phone, code, status, message in REGISTRATIONS:
            Registration.objects.get_or_create(
                registration_id=reg_id,
                defaults=dict(full_name=name, email=email, phone=phone,
                              workshop=Workshop.objects.get(code=code),
                              status=status, message=message),
            )
        self.stdout.write(self.style.SUCCESS(
            f"{Workshop.objects.count()} workshops and {Registration.objects.count()} registrations ready."))
