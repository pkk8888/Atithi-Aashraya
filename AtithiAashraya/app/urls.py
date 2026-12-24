from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (register_view, login_view, profile_view, hotel_list,
                    hotel_create, request_create, request_list,
                    request_approve, request_reject, request_documents)

urlpatterns = [
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("profile/", profile_view, name="profile"),
    path("hotels/", hotel_list, name="hotel-list"),
    path("hotels/create/", hotel_create, name="hotel-create"),
    path("requests/", request_list, name="request-list"),
    path("requests/create/", request_create, name="request-create"),
    path("requests/<int:request_id>/approve/", request_approve, name="request-approve"),
    path("requests/<int:request_id>/reject/", request_reject, name="request-reject"),
    path("requests/<int:request_id>/documents/", request_documents,
         name="request-documents"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
]