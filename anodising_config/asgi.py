"""
ASGI config for anodising_config project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'anodising_config.settings')

application = get_asgi_application()
