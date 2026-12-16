# import requests

# from django.conf import settings
# from rest_framework.authentication import BaseAuthentication
# from rest_framework.exceptions import AuthenticationFailed, PermissionDenied


# class OIDCPrincipal:
#     """Usuario autenticado por OLIMPO (no es un usuario local de Django)."""

#     def __init__(self, context):
#         self.context = context
#         self.id = context["sub"]
#         self.sub = context["sub"]
#         self.external_id = context.get("external_id")
#         self.username = self.external_id or self.sub
#         self.full_name = context.get("full_name") or self.username
#         self.email = context.get("email")

#         self.is_authenticated = True
#         self.is_anonymous = False
        
#     # @property
#     # def external_id(self):
#     #     return self.id

#     # @property
#     # def roles(self):
#     #     return self.context.get("rol", [])

#     # @property
#     # def permissions(self):
#     #     return self.context.get("permissions", [])

#     def __str__(self):
#         return str(self.username)


# class OIDCAuthentication(BaseAuthentication):
#     """
#     Valida el Bearer del usuario llamando a /api/v1/apps/me/ de OLIMPO,
#     que devuelve identidad, roles y permisos para esta aplicación.
#     """

#     def authenticate(self, request):
#         header = request.headers.get("Authorization", "")
#         if not header:
#             return None

#         parts = header.split()
#         if len(parts) != 2 or parts[0].lower() != "bearer":
#             raise AuthenticationFailed("El encabezado Authorization debe usar Bearer.")

#         try:
#             response = requests.get(
#                 settings.OLIMPO_APP_CONTEXT_URL,
#                 headers={"Authorization": f"Bearer {parts[1]}"},
#                 timeout=5,
#             )
#         except requests.RequestException:
#             raise AuthenticationFailed("No fue posible conectar con OLIMPO.")

#         if response.status_code == 401:
#             raise AuthenticationFailed("El token no es válido o ha expirado.")
#         if response.status_code == 403:
#             raise PermissionDenied("No tienes acceso a Khronos.")
#         if not response.ok:
#             raise AuthenticationFailed("OLIMPO no pudo validar la sesión.")

#         try:
#             context = response.json()
#         except ValueError:
#             raise AuthenticationFailed("OLIMPO devolvió una respuesta inválida.")

#         if context.get("application") != settings.APPLICATION_CODE:
#             raise PermissionDenied("El token no pertenece a Khronos.")

#         return OIDCPrincipal(context), context

#     def authenticate_header(self, request):
#         return "Bearer"

import hashlib

import requests

from django.conf import settings
from django.core.cache import cache
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied

from apps.core.olimpo_session import olimpo_session

# Segundos que se reutiliza la respuesta de OLIMPO para un mismo token.
CONTEXT_CACHE_SECONDS = 30


class OIDCPrincipal:
    """Usuario autenticado por OLIMPO (no es un usuario local de Django)."""

    def __init__(self, context):
        self.context = context
        self.id = context["sub"]
        self.sub = context["sub"]
        self.external_id = context.get("external_id")
        self.username = self.external_id or self.sub
        self.full_name = context.get("full_name") or self.username
        self.email = context.get("email")

        self.is_authenticated = True
        self.is_anonymous = False

    def __str__(self):
        return str(self.username)


class OIDCAuthentication(BaseAuthentication):
    """
    Valida el Bearer del usuario llamando a /api/v1/apps/me/ de OLIMPO,
    que devuelve identidad, roles y permisos para esta aplicación.
    """

    def authenticate(self, request):
        header = request.headers.get("Authorization", "")
        if not header:
            return None

        parts = header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise AuthenticationFailed("El encabezado Authorization debe usar Bearer.")

        # Se guarda el hash, nunca el token.
        cache_key = "olimpo:me:" + hashlib.sha256(parts[1].encode()).hexdigest()
        context = cache.get(cache_key)
        if context is not None:
            return OIDCPrincipal(context), context

        try:
            response = olimpo_session.get(
                settings.OLIMPO_APP_CONTEXT_URL,
                headers={"Authorization": f"Bearer {parts[1]}"},
                timeout=5,
            )
        except requests.RequestException:
            raise AuthenticationFailed("No fue posible conectar con OLIMPO.")

        if response.status_code == 401:
            raise AuthenticationFailed("El token no es válido o ha expirado.")
        if response.status_code == 403:
            raise PermissionDenied("No tienes acceso a Khronos.")
        if not response.ok:
            raise AuthenticationFailed("OLIMPO no pudo validar la sesión.")

        try:
            context = response.json()
        except ValueError:
            raise AuthenticationFailed("OLIMPO devolvió una respuesta inválida.")

        if context.get("application") != settings.APPLICATION_CODE:
            raise PermissionDenied("El token no pertenece a Khronos.")

        # Solo llegan aquí las respuestas válidas.
        cache.set(cache_key, context, CONTEXT_CACHE_SECONDS)

        return OIDCPrincipal(context), context

    def authenticate_header(self, request):
        return "Bearer"