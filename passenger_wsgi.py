import sys
import os

# Add the project directory to the system path
project_home = os.environ.get('WEWA_PROJECT_HOME', os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_home)

# Set the Django settings module - use production if .env exists, else default
env_file = os.path.join(project_home, '.env')
if os.path.exists(env_file):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings_prod')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')

# Import WSGI application ONCE
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
