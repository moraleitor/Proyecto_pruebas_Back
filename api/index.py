# Este archivo sirve para que Vercel pueda arrancar el backend de Django.
# Vercel busca una variable llamada "app" y la usa para responder las peticiones.

from config.wsgi import application  # aplicación WSGI normal de Django

# Nombre que espera Vercel
app = application
