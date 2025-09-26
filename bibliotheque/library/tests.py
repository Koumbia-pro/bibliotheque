from django.test import TestCase
from django.core.exceptions import ValidationError
from .models import Book, Reader, Reservation

class BookModelTest(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="Le Petit Prince",
            author="Antoine de Saint-Exupéry",
            year=1943
        )
    
    def test_book_creation(self):
        self.assertEqual(self.book.title, "Le Petit Prince")
        self.assertEqual(self.book.author, "Antoine de Saint-Exupéry")
        self.assertEqual(self.book.year, 1943)
        self.assertTrue(self.book.is_available())
    
    def test_book_str(self):
        self.assertEqual(str(self.book), "Le Petit Prince (Antoine de Saint-Exupéry, 1943)")

class ReaderModelTest(TestCase):
    def setUp(self):
        self.reader = Reader.objects.create(
            name="Jean Dupont",
            email="jean.dupont@email.com"
        )
    
    def test_reader_creation(self):
        self.assertEqual(self.reader.name, "Jean Dupont")
        self.assertEqual(self.reader.email, "jean.dupont@email.com")
    
    def test_reader_str(self):
        self.assertEqual(str(self.reader), "Jean Dupont (jean.dupont@email.com)")

class ReservationModelTest(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="Test Book",
            author="Test Author",
            year=2020
        )
        self.reader = Reader.objects.create(
            name="Test Reader",
            email="test@email.com"
        )
    
    def test_reservation_creation(self):
        reservation = Reservation.objects.create(
            book=self.book,
            reader=self.reader
        )
        self.assertEqual(reservation.book, self.book)
        self.assertEqual(reservation.reader, self.reader)
        self.assertTrue(reservation.is_active)
    
    def test_unique_active_reservation_per_book(self):
        # Première réservation
        Reservation.objects.create(book=self.book, reader=self.reader)
        
        # Deuxième réservation pour le même livre devrait échouer
        reader2 = Reader.objects.create(name="Reader 2", email="reader2@email.com")
        reservation2 = Reservation(book=self.book, reader=reader2)
        
        with self.assertRaises(ValidationError):
            reservation2.full_clean()  # Utiliser full_clean() au lieu de save() pour tester la validation
    
    def test_cancel_reservation(self):
        reservation = Reservation.objects.create(book=self.book, reader=self.reader)
        self.assertTrue(reservation.is_active)
        
        reservation.cancel()
        self.assertFalse(reservation.is_active)
    
    def test_book_availability(self):
        # Livre disponible avant réservation
        self.assertTrue(self.book.is_available())
        
        # Créer une réservation
        reservation = Reservation.objects.create(book=self.book, reader=self.reader)
        
        # Livre non disponible après réservation
        self.assertFalse(self.book.is_available())
        
        # Annuler la réservation
        reservation.cancel()
        
        # Livre à nouveau disponible
        self.assertTrue(self.book.is_available())

class ViewTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(
            title="View Test Book",
            author="View Test Author",
            year=2021
        )
        self.reader = Reader.objects.create(
            name="View Test Reader",
            email="viewtest@email.com"
        )
    
    def test_book_list_view(self):
        response = self.client.get('/library/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "View Test Book")
    
    def test_reader_list_view(self):
        response = self.client.get('/library/readers/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "View Test Reader")
    
    def test_reservation_list_view(self):
        response = self.client.get('/library/reservations/')
        self.assertEqual(response.status_code, 200)
    
    def test_reservation_flow(self):
        # Accéder à la page de réservation
        response = self.client.get(f'/library/reserve/{self.book.id}/')
        self.assertEqual(response.status_code, 200)
        
        # Faire une réservation
        response = self.client.post(f'/library/reserve/{self.book.id}/', {
            'reader_name': 'New Reader',
            'reader_email': 'newreader@email.com'
        })
        
        # Vérifier que la réservation a été créée
        self.assertEqual(Reservation.objects.count(), 1)
        reservation = Reservation.objects.first()
        self.assertEqual(reservation.book, self.book)
        self.assertEqual(reservation.reader.name, 'New Reader')