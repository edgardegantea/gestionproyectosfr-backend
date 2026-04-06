# backend/passenger_wsgi.py
import sys
import os

# Opcional: Asegurar que el directorio actual está en el path de Python
INTERP = os.path.expanduser("/var/www/vhosts/maewalliscorp.org/gestionproyectosback.maewalliscorp.org/venv/bin/python")
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

sys.path.append(os.getcwd())

# Importar la fábrica de la aplicación y crear la instancia
from app import create_app
application = create_app()