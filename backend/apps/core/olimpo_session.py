from http.cookiejar import DefaultCookiePolicy

import requests

# Sesión compartida: reutiliza la conexión con OLIMPO en lugar de abrir una por petición.
olimpo_session = requests.Session()

# No guardar cookies: la sesión la comparten todos los usuarios.
olimpo_session.cookies.set_policy(DefaultCookiePolicy(allowed_domains=[]))