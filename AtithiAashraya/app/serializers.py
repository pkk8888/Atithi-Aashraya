from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.validators import FileExtensionValidator
from .models import User, Hotel, HotelRequest, RequestDocument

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
        try:
            validate_password(data["password"], User(
                username=data["email"], email=data["email"],
                full_name=data["full_name"]))
        except ValidationError as e:
            raise serializers.ValidationError({"password": e.messages})
        return data

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        return User.objects.create_user(username=validated_data["email"],
                                        **validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        account = User.objects.filter(email__iexact=data["email"]).first()
        user = account and authenticate(username=account.username,
                                        password=data["password"])
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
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

        

class RequestDocumentSerializer(serializers.ModelSerializer):
    file = serializers.FileField(
        source="file_path", write_only=True,
        validators=[FileExtensionValidator(["pdf", "jpg", "jpeg", "png"])])
    file_name = serializers.CharField(source="file_path.name", read_only=True)

    class Meta:
        model = RequestDocument
        fields = ["request_document_id", "document_type", "file", "file_name"]

    def validate_file(self, value):
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("File must be 5 MB or smaller.")
        return value