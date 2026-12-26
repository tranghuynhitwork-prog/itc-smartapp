from .base import *
from importlib.util import find_spec

DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

if find_spec('debug_toolbar') is not None:
    INSTALLED_APPS = [*INSTALLED_APPS, 'debug_toolbar']
    MIDDLEWARE = [*MIDDLEWARE[:1], 'debug_toolbar.middleware.DebugToolbarMiddleware', *MIDDLEWARE[1:]]
    INTERNAL_IPS = ['127.0.0.1', '::1']
