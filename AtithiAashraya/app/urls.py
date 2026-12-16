from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (register_view, login_view, profile_view,
                    hotel_list, hotel_create)

urlpatterns = [
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("profile/", profile_view, name="profile"),
    path("hotels/", hotel_list, name="hotel-list"),
    path("hotels/create/", hotel_create, name="hotel-create"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
]