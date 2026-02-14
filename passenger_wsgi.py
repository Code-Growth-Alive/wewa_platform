import sys
import os

# Add the project directory to the system path
project_home = os.path.join(os.environ['HOME'], 'wewa_platform')
sys.path.insert(0, os.path.join(project_home, 'backend'))

# Set the Django settings module - use production if .env exists, else default
env_file = os.path.join(project_home, '.env')
if os.path.exists(env_file):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings_prod')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')

# Import WSGI application ONCE
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()