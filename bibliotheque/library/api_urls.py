from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import BookViewSet, ReaderViewSet, ReservationViewSet, create_reservation, cancel_reservation_api

router = DefaultRouter()
router.register(r'books', BookViewSet)
router.register(r'readers', ReaderViewSet)
router.register(r'reservations', ReservationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('reserve/', create_reservation, name='api_create_reservation'),
    path('reservations/<int:reservation_id>/cancel/', cancel_reservation_api, name='api_cancel_reservation'),
]