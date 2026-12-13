# TEMPORAL: muestra las cabeceras para encontrar la ruta original
import json
from config.wsgi import application

def app(environ, start_response):
    if "__dbg" in environ.get("QUERY_STRING", ""):
        datos = {k: v for k, v in environ.items() if k.startswith("HTTP_") or k in ("PATH_INFO", "REQUEST_URI", "RAW_URI", "QUERY_STRING", "SCRIPT_NAME")}
        cuerpo = json.dumps(datos).encode()
        start_response("200 OK", [("Content-Type", "application/json")])
        return [cuerpo]
    return application(environ, start_response)
