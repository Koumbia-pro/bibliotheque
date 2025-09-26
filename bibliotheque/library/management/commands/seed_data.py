# library/management/commands/seed_data.py
from django.core.management.base import BaseCommand
from library.models import Book, Reader, Reservation
import random
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Peuple la base de données avec des données de test'

    def handle(self, *args, **options):
        self.stdout.write('Début du peuplement des données...')

        # Nettoyer les données existantes
        Reservation.objects.all().delete()
        Book.objects.all().delete()
        Reader.objects.all().delete()

        # Créer des livres
        books_data = [
            {"title": "Le Petit Prince", "author": "Antoine de Saint-Exupéry", "year": 1943},
            {"title": "1984", "author": "George Orwell", "year": 1949},
            {"title": "Harry Potter à l'école des sorciers", "author": "J.K. Rowling", "year": 1997},
            {"title": "Orgueil et Préjugés", "author": "Jane Austen", "year": 1813},
            {"title": "Le Seigneur des Anneaux", "author": "J.R.R. Tolkien", "year": 1954},
            {"title": "Da Vinci Code", "author": "Dan Brown", "year": 2003},
            {"title": "Millénium", "author": "Stieg Larsson", "year": 2005},
            {"title": "L'Alchimiste", "author": "Paulo Coelho", "year": 1988},
        ]

        books = []
        for book_data in books_data:
            book = Book.objects.create(**book_data)
            books.append(book)
            self.stdout.write(f'Livre créé: {book.title}')

        # Créer des lecteurs
        readers_data = [
            {"name": "Marie Dupont", "email": "marie.dupont@email.com"},
            {"name": "Pierre Martin", "email": "pierre.martin@email.com"},
            {"name": "Sophie Lambert", "email": "sophie.lambert@email.com"},
            {"name": "Thomas Bernard", "email": "thomas.bernard@email.com"},
        ]

        readers = []
        for reader_data in readers_data:
            reader = Reader.objects.create(**reader_data)
            readers.append(reader)
            self.stdout.write(f'Lecteur créé: {reader.name}')

        # Créer quelques réservations
        reservations_data = [
            {"book": books[0], "reader": readers[0]},
            {"book": books[1], "reader": readers[1]},
        ]

        for reservation_data in reservations_data:
            reservation = Reservation.objects.create(**reservation_data)
            self.stdout.write(f'Réservation créée: {reservation}')

        self.stdout.write(
            self.style.SUCCESS('Peuplement des données terminé avec succès!')
        )
        self.stdout.write(f'- {Book.objects.count()} livres créés')
        self.stdout.write(f'- {Reader.objects.count()} lecteurs créés')
        self.stdout.write(f'- {Reservation.objects.count()} réservations créées')