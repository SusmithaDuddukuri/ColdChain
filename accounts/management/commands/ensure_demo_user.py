from django.contrib.auth.models import User
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the local demo account if it does not exist."

    def handle(self, *args, **options):
        if not User.objects.filter(username="demo").exists():
            User.objects.create_user("demo", "demo@example.com", "ColdChain@2026")
