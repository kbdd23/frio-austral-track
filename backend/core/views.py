from django.contrib.auth import get_user_model
from rest_framework import viewsets
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from .permissions import EsAdministrador
from .serializers import UsuarioSerializer

Usuario = get_user_model()


class TokenConRolSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['rol'] = user.rol
        token['nombre'] = user.get_full_name() or user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['usuario'] = {
            'id': self.user.id,
            'username': self.user.username,
            'rol': self.user.rol,
            'nombre': self.user.get_full_name() or self.user.username,
        }
        return data


class LoginView(TokenObtainPairView):
    serializer_class = TokenConRolSerializer


class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all().order_by('id')
    serializer_class = UsuarioSerializer
    permission_classes = [EsAdministrador]
