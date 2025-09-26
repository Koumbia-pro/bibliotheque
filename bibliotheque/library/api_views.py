from rest_framework import viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Book, Reader, Reservation
from .serializers import (BookSerializer, ReaderSerializer, 
                         ReservationSerializer, CreateReservationSerializer)

class BookViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    filterset_fields = ['author', 'year']

class ReaderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Reader.objects.all()
    serializer_class = ReaderSerializer

class ReservationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer

@api_view(['POST'])
def create_reservation(request):
    """API endpoint pour créer une réservation"""
    serializer = CreateReservationSerializer(data=request.data)
    
    if serializer.is_valid():
        reservation = serializer.save()
        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def cancel_reservation_api(request, reservation_id):
    """API endpoint pour annuler une réservation"""
    reservation = get_object_or_404(Reservation, id=reservation_id)
    
    if not reservation.is_active:
        return Response({"error": "Cette réservation est déjà annulée."}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    reservation.cancel()
    return Response({"message": "Réservation annulée avec succès."})