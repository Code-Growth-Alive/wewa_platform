import sys
import os

# Path to your project directory
INTERP = os.path.join(os.environ['HOME'], 'wewa_platform', 'env', 'bin', 'python')

# Use the virtual environment Python
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

# Add the project directory to the system path
sys.path.insert(0, os.path.join(os.environ['HOME'], 'wewa_platform', 'backend'))

# Set the Django settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'main.settings_prod'

# Load environment variables from .env file
from pathlib import Path
env_file = Path(os.environ['HOME']) / 'wewa_platform' / '.env'
if env_file.exists():
    from decouple import Config, RepositoryEnv
    config = Config(RepositoryEnv(str(env_file)))

# Import the WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
