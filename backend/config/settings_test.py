"""Configuración solo para pruebas: SQLite en memoria, sin tocar MySQL.

    python manage.py test --settings=config.settings_test
"""
from .settings import *  # noqa: F401,F403

DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
SECRET_KEY = 'clave-exclusiva-de-las-pruebas-automatizadas'
