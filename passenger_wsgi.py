import sys
import os

# Try to use shared environment Python from cPanel, fallback to system Python
INTERP = os.path.join(os.environ['HOME'], 'env', 'bin', 'python')

# Only switch interpreter if the path exists and is different
if os.path.exists(INTERP) and sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)
import sys
import os

# Try to use shared environment Python from cPanel, fallback to system Python
INTERP = os.path.join(os.environ['HOME'], 'env', 'bin', 'python')

# Only switch interpreter if the path exists and is different
if os.path.exists(INTERP) and sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

# Add the project directory to the system path
project_home = os.path.join(os.environ['HOME'], 'wewa_platform')
sys.path.insert(0, os.path.join(project_home, 'backend'))

# Set the Django settings module - use production if .env exists, else default
env_file = os.path.join(project_home, '.env')
if os.path.exists(env_file):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings_prod')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')

# Import the WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()

# Add the project directory to the system path
project_home = os.path.join(os.environ['HOME'], 'wewa_platform')
sys.path.insert(0, os.path.join(project_home, 'backend'))

# Set the Django settings module - use production if .env exists, else default
env_file = os.path.join(project_home, '.env')
if os.path.exists(env_file):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings_prod')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')

# Import the WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
