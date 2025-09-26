from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Book, Reader, Reservation

class BookAPITest(APITestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="API Test Book",
            author="API Test Author",
            year=2023
        )
    
    def test_get_books(self):
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_filter_books_by_year(self):
        response = self.client.get('/api/books/?year=2023')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

class ReservationAPITest(APITestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="Reservation API Book",
            author="Test Author",
            year=2023
        )
        self.reader = Reader.objects.create(
            name="API Test Reader",
            email="apitest@email.com"
        )
    
    def test_create_reservation(self):
        data = {
            'book': self.book.id,
            'reader': self.reader.id
        }
        response = self.client.post('/api/reserve/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Reservation.objects.exists())
    
    def test_create_reservation_unavailable_book(self):
        # Créer une première réservation
        Reservation.objects.create(book=self.book, reader=self.reader)
        
        # Essayer de créer une deuxième réservation pour le même livre
        reader2 = Reader.objects.create(name="Reader 2", email="reader2@email.com")
        data = {
            'book': self.book.id,
            'reader': reader2.id
        }
        response = self.client.post('/api/reserve/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)