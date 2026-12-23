from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Hotel, HotelRequest


class RegisterSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="pk", read_only=True)
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "full_name", "email", "phone_number",
                  "password", "confirm_password"]

    def validate(self, data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."})
        return data

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        return User.objects.create_user(username=validated_data["email"],
                                        **validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(username=data["email"], password=data["password"])
        if user is None:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account is inactive.")
        refresh = RefreshToken.for_user(user)
        return {
            "message": "Login successful.",
            "user": {
                "id": user.pk,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role,
            },
            "tokens": {
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
            },
        }

class ProfileSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source="pk", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "full_name", "email", "phone_number", "role"]


class HotelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hotel
        fields = ["hotel_id", "name", "hotel_type", "star_rating", "address",
                  "city", "area", "phone", "email", "website", "description",
                  "check_in_time", "check_out_time", "cancellation_policy",
                  "registration_number", "pan_number", "vat_number", "status"]
        read_only_fields = ["status"]


class PublicHotelSerializer(HotelSerializer):
    """Leaves out registration and tax numbers."""

    class Meta(HotelSerializer.Meta):
        fields = [f for f in HotelSerializer.Meta.fields
                  if f not in ("registration_number", "pan_number", "vat_number")]


class HotelRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = HotelRequest
        fields = ["request_id", "request_reference", "hotel_name", "hotel_type",
                  "star_rating", "address", "city", "area", "phone", "email",
                  "website", "description", "check_in_time", "check_out_time",
                  "cancellation_policy", "owner_name", "owner_email", "owner_phone",
                  "registration_number", "pan_number", "status", "rejection_reason",
                  "submitted_at", "reviewed_at"]
        read_only_fields = ["request_reference", "status", "rejection_reason",
                            "submitted_at", "reviewed_at"]