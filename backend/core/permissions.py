from rest_framework.permissions import BasePermission, SAFE_METHODS


def _rol(usuario):
    return getattr(usuario, 'rol', None)


class EsAdministrador(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and _rol(request.user) == 'ADMINISTRADOR'


class EsGerencia(BasePermission):
    """Panel completo: solo Administrador y Encargado de operaciones."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and _rol(request.user) in ('ADMINISTRADOR', 'OPERACIONES')


class EsAdministradorUOperaciones(BasePermission):
    """Administrador y Encargado de operaciones gestionan; el resto solo lee."""
    def has_permission(self, request, view):
        usuario = request.user
        if not usuario.is_authenticated:
            return False
        if _rol(usuario) in ('ADMINISTRADOR', 'OPERACIONES'):
            return True
        return request.method in SAFE_METHODS
