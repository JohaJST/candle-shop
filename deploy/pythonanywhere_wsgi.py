"""Содержимое WSGI-файла во вкладке Web на PythonAnywhere."""
import getpass
import os
import sys

project = f"/home/{getpass.getuser()}/candle-shop"
os.chdir(project)
sys.path.insert(0, project)

from config.wsgi import application  # noqa: E402, F401
