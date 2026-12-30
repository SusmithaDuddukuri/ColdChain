"""One command start: python run.py"""
import subprocess
import sys

for command in (["migrate", "--noinput"], ["seed_demo"], ["ensure_demo_user"]):
    subprocess.check_call([sys.executable, "manage.py", *command])
print("\nOpen http://127.0.0.1:8000  |  demo user: demo  password: ColdChain@2026\n")
subprocess.call([sys.executable, "manage.py", "runserver", "127.0.0.1:8000", "--noreload"])
