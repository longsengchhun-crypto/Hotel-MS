import os
from pathlib import Path

from django.core.wsgi import get_wsgi_application


BASE_DIR = Path(__file__).resolve().parent.parent

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "daun_penh_palace_system.settings")
os.environ.setdefault("USE_SQLITE", "False")

app = get_wsgi_application()
