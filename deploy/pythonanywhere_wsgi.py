"""
PythonAnywhere WSGI configuration template for Smarak Haldar Executive Portfolio.
Copy the contents below into your PythonAnywhere Web tab -> WSGI configuration file:
  /var/www/<YOUR_USERNAME>_pythonanywhere_com_wsgi.py
Replace <YOUR_USERNAME> with your exact PythonAnywhere username.
"""
import os
import sys

# Path to your uploaded or cloned Django project root on PythonAnywhere
PROJECT_HOME = '/home/<YOUR_USERNAME>/smarak-haldar-portfolio'
if PROJECT_HOME not in sys.path:
    sys.path.insert(0, PROJECT_HOME)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
