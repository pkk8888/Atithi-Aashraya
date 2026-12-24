import uuid

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Hotel, HotelRequest, StaffProfile, User
from .permissions import role_required
from .serializers import (RegisterSerializer, LoginSerializer, ProfileSerializer,
                          HotelSerializer, PublicHotelSerializer,
                          HotelRequestSerializer, RequestDocumentSerializer)


def error(message):
    return Response({"detail": message}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response({"message": "Registration successful.",
                         "user": RegisterSerializer(user).data},
                        status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        return Response(serializer.validated_data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def profile_view(request):
    return Response(ProfileSerializer(request.user).data)


@api_view(["GET"])
@permission_classes([AllowAny])
def hotel_list(request):
    hotels = Hotel.objects.filter(status=Hotel.Status.ACTIVE)
    city = request.query_params.get("city")
    if city:
        hotels = hotels.filter(city__icontains=city)
    return Response(PublicHotelSerializer(hotels, many=True).data)


@api_view(["POST"])
@permission_classes([role_required("PLATFORM_OWNER")])
def hotel_create(request):
    serializer = HotelSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def request_create(request):
    serializer = HotelRequestSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(submitted_by_user=request.user,
                        request_reference="REQ-" + uuid.uuid4().hex[:10].upper())
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([role_required("PLATFORM_OWNER")])
def request_list(request):
    requests = HotelRequest.objects.order_by("-submitted_at")
    return Response(HotelRequestSerializer(requests, many=True).data)


@api_view(["POST"])
@permission_classes([role_required("PLATFORM_OWNER")])
@transaction.atomic
def request_approve(request, request_id):
    item = get_object_or_404(HotelRequest.objects.select_for_update(), pk=request_id)
    if item.status != HotelRequest.Status.PENDING:
        return error("This request has already been reviewed.")
    if Hotel.objects.filter(registration_number=item.registration_number).exists():
        return error("A hotel with this registration number already exists.")
    owner = item.submitted_by_user
    if owner:
        if owner.role not in (User.Role.GUEST, User.Role.HOTEL_ADMIN):
            return error("This applicant's role cannot become a hotel admin.")
        if StaffProfile.objects.filter(user=owner).exists():
            return error("This applicant is already linked to a hotel.")

    copied = ["hotel_type", "star_rating", "address", "city", "area", "phone",
              "email", "website", "description", "check_in_time", "check_out_time",
              "cancellation_policy", "registration_number", "pan_number"]
    hotel = Hotel.objects.create(name=item.hotel_name,
                                 **{field: getattr(item, field) for field in copied})
    if owner:
        owner.role = User.Role.HOTEL_ADMIN
        owner.save(update_fields=["role"])
        StaffProfile.objects.create(user=owner, hotel=hotel, position="Hotel Admin")

    item.hotel = hotel
    item.status = HotelRequest.Status.APPROVED
    item.reviewed_by_user = request.user
    item.reviewed_at = timezone.now()
    item.save()
    return Response({"message": "Request approved.", "hotel_id": hotel.pk})


@api_view(["POST"])
@permission_classes([role_required("PLATFORM_OWNER")])
@transaction.atomic
def request_reject(request, request_id):
    item = get_object_or_404(HotelRequest.objects.select_for_update(), pk=request_id)
    if item.status != HotelRequest.Status.PENDING:
        return error("This request has already been reviewed.")
    reason = str(request.data.get("rejection_reason", "")).strip()
    if not reason:
        return error("rejection_reason is required.")
    item.status = HotelRequest.Status.REJECTED
    item.rejection_reason = reason
    item.reviewed_by_user = request.user
    item.reviewed_at = timezone.now()
    item.save()
    return Response({"message": "Request rejected."})



@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def request_documents(request, request_id):
    item = get_object_or_404(HotelRequest, pk=request_id)
    is_applicant = item.submitted_by_user == request.user
    if not is_applicant and request.user.role != "PLATFORM_OWNER":
        return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

    if request.method == "GET":
        return Response(RequestDocumentSerializer(item.documents.all(), many=True).data)

    if not is_applicant:
        return Response({"detail": "Only the applicant can upload documents."},
                        status=status.HTTP_403_FORBIDDEN)
    if item.status != HotelRequest.Status.PENDING:
        return error("This request has already been reviewed.")
    serializer = RequestDocumentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(request=item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)