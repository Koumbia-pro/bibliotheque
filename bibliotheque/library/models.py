from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name="Titre")
    author = models.CharField(max_length=100, verbose_name="Auteur")
    year = models.IntegerField(verbose_name="Année de publication")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Livre"
        verbose_name_plural = "Livres"
        ordering = ['title']

    def __str__(self):
        return f"{self.title} ({self.author}, {self.year})"

    def is_available(self):
        """Vérifie si le livre est disponible pour réservation"""
        return not self.reservations.filter(is_active=True).exists()

class Reader(models.Model):
    name = models.CharField(max_length=100, verbose_name="Nom")
    email = models.EmailField(verbose_name="Email", unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Lecteur"
        verbose_name_plural = "Lecteurs"
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.email})"

class Reservation(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reservations', verbose_name="Livre")
    reader = models.ForeignKey(Reader, on_delete=models.CASCADE, related_name='reservations', verbose_name="Lecteur")
    reservation_date = models.DateTimeField(auto_now_add=True, verbose_name="Date de réservation")
    is_active = models.BooleanField(default=True, verbose_name="Réservation active")

    class Meta:
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"
        ordering = ['-reservation_date']
        constraints = [
            models.UniqueConstraint(
                fields=['book'], 
                condition=models.Q(is_active=True),
                name='unique_active_reservation_per_book'
            )
        ]

    def __str__(self):
        status = "Active" if self.is_active else "Terminée"
        return f"{self.book.title} → {self.reader.name} ({status})"

    def clean(self):
        """Validation personnalisée pour la réservation"""
        if self.is_active:
            # Vérifier si le livre est déjà réservé
            existing_reservation = Reservation.objects.filter(
                book=self.book, 
                is_active=True
            ).exclude(pk=self.pk).exists()
            
            if existing_reservation:
                raise ValidationError("Ce livre est déjà réservé.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def cancel(self):
        """Annuler la réservation"""
        self.is_active = False
        self.save()