from asgiref.wsgi import WsgiToAsgi
from app import app as flask_app

# Wrap the Flask WSGI app with an ASGI adapter for uvicorn
app = WsgiToAsgi(flask_app)
