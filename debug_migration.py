import os
import sys
import django
from django.conf import settings
from django.core.management import call_command
import traceback

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_chatbot.settings')
django.setup()

def run_debug():
    log = []
    
    # Check Pillow
    try:
        import PIL
        log.append(f"Pillow version: {PIL.__version__}")
    except ImportError:
        log.append("ERROR: Pillow is NOT installed.")
    
    # Run MakeMigrations
    try:
        log.append("\nRunning makemigrations...")
        call_command('makemigrations', 'chat', verbosity=3)
        log.append("makemigrations success")
    except Exception:
        log.append(f"makemigrations failed:\n{traceback.format_exc()}")
        
    # Run Migrate
    try:
        log.append("\nRunning migrate...")
        call_command('migrate', verbosity=3)
        log.append("migrate success")
    except Exception:
        log.append(f"migrate failed:\n{traceback.format_exc()}")

    # Write log
    with open('migration_debug_log.txt', 'w') as f:
        f.write('\n'.join(log))

if __name__ == "__main__":
    run_debug()
