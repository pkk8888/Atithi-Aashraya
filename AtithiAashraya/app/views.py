from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import Hotel
from .permissions import role_required
from .serializers import (RegisterSerializer, LoginSerializer,
                          ProfileSerializer, HotelSerializer)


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
    hotels = Hotel.objects.filter(is_active=True)
    city = request.query_params.get("city")
    if city:
        hotels = hotels.filter(city__icontains=city)
    return Response(HotelSerializer(hotels, many=True).data)


@api_view(["POST"])
@permission_classes([role_required("HOTEL_ADMIN")])
def hotel_create(request):
    serializer = HotelSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)