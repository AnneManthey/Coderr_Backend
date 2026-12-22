from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.serializers import AuthTokenSerializer
from rest_framework.generics import ListAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from auth_app.models import User

from .permissions import IsProfileOwnerOrReadOnly
from .serializers import (
    BusinessProfileSerializer,
    CustomerProfileSerializer,
    ProfileDetailSerializer,
    RegistrationSerializer,
)


def build_auth_response(user: User) -> dict:
    """Returns the token and basic user data for auth responses."""
    token, _ = Token.objects.get_or_create(user=user)
    return {
        "token": token.key,
        "username": user.username,
        "email": user.email,
        "user_id": user.id,
    }


class RegistrationView(APIView):
    """Registers a new customer or business user.

    Authentication is switched off, so a stale token in the header
    cannot block the request.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Creates the user and answers with token and user data."""
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            build_auth_response(user), status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    """Logs a user in and returns their token.

    Authentication is switched off, so a stale token in the header
    cannot block the request.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        """Checks the credentials and answers with token and user data."""
        serializer = AuthTokenSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        return Response(build_auth_response(user), status=status.HTTP_200_OK)


class ProfileDetailView(RetrieveUpdateAPIView):
    """Shows any profile, lets users update only their own.

    PUT is not part of the API, only partial updates via PATCH.
    """

    queryset = User.objects.all()
    serializer_class = ProfileDetailSerializer
    permission_classes = [IsAuthenticated, IsProfileOwnerOrReadOnly]
    http_method_names = ["get", "patch", "head", "options"]


class BusinessProfileListView(ListAPIView):
    """Lists all business profiles."""

    queryset = User.objects.filter(type="business")
    serializer_class = BusinessProfileSerializer
    permission_classes = [IsAuthenticated]


class CustomerProfileListView(ListAPIView):
    """Lists all customer profiles."""

    queryset = User.objects.filter(type="customer")
    serializer_class = CustomerProfileSerializer
    permission_classes = [IsAuthenticated]
