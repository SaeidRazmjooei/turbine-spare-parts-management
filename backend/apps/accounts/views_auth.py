"""Auth views: login, logout, profile, change password, password reset."""
from django.contrib.auth import get_user_model
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.accounts.serializers_auth import (
    AuthUserSerializer,
    ChangePasswordSerializer,
    LoginResponseSerializer,
    PasswordResetRequestSerializer,
    SetPasswordSerializer,
    UpdateProfileSerializer,
)
from utils.exceptions import error_response, success_response

User = get_user_model()


def get_tokens_for_user(user: User) -> dict[str, str]:
    """Generate JWT token pair for a user."""
    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }


class LoginView(APIView):
    """Authenticate user and return JWT tokens + user profile."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        """Handle login request."""
        from apps.accounts.serializers_auth import UserLoginSerializer

        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return error_response(
                "Invalid credentials.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.check_password(password):
            return error_response(
                "Invalid credentials.",
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_active:
            return error_response(
                "Account is disabled.",
                status_code=status.HTTP_403_FORBIDDEN,
            )

        tokens = get_tokens_for_user(user)
        user_data = AuthUserSerializer(user).data

        return success_response(
            data={
                "access": tokens["access"],
                "refresh": tokens["refresh"],
                "user": user_data,
            },
            detail="Login successful.",
        )


class LogoutView(APIView):
    """Blacklist the refresh token to log the user out."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Handle logout request by blacklisting the refresh token."""
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return error_response(
                "Refresh token is required.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            return error_response(
                "Invalid or expired token.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        return success_response(detail="Logout successful.")


class ProfileView(APIView):
    """Get or update the authenticated user's profile."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Return the current user's profile."""
        user_data = AuthUserSerializer(request.user).data
        return success_response(data={"user": user_data})

    def patch(self, request):
        """Update the current user's profile fields."""
        serializer = UpdateProfileSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        user_data = AuthUserSerializer(request.user).data
        return success_response(
            data={"user": user_data},
            detail="Profile updated.",
        )


class ChangePasswordView(APIView):
    """Change the authenticated user's password."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Handle password change request."""
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)

        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password"])

        return success_response(detail="Password changed successfully.")


class PasswordResetRequestView(APIView):
    """Request a password reset (sends email in production)."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        """Handle password reset request."""
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        try:
            user = User.objects.get(email=email, is_active=True)
            # In production, send email with reset token
            # For now, return success regardless (don't reveal if email exists)
        except User.DoesNotExist:
            pass

        return success_response(
            detail="If the email exists, a password reset link has been sent.",
        )


class PasswordResetConfirmView(APIView):
    """Set a new password using a reset token."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        """Handle password reset confirm."""
        serializer = SetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # In production, validate the token against stored tokens
        # For now, return a placeholder response
        return success_response(
            detail="Password has been reset successfully.",
        )
