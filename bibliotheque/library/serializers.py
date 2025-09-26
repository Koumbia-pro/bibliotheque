from rest_framework import serializers
from .models import Book, Reader, Reservation

class BookSerializer(serializers.ModelSerializer):
    is_available = serializers.ReadOnlyField()
    
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'year', 'is_available', 'created_at']

class ReaderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reader
        fields = ['id', 'name', 'email', 'created_at']

class ReservationSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)
    reader_name = serializers.CharField(source='reader.name', read_only=True)
    
    class Meta:
        model = Reservation
        fields = ['id', 'book', 'book_title', 'reader', 'reader_name', 
                 'reservation_date', 'is_active']

class CreateReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ['book', 'reader']
    
    def validate(self, data):
        book = data['book']
        if not book.is_available():
            raise serializers.ValidationError("Ce livre est déjà réservé.")
        return data