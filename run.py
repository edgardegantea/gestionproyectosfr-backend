from app import create_app
from app.models import *

app = create_app()

if __name__ == '__main__':
    # Agregamos port=5001
    app.run(debug=True, port=5001)