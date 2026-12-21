"""WSGI entry for production servers, e.g. waitress-serve wsgi:application"""
from web_app import create_app

application = create_app()
