from django.contrib import admin
from django.utils.html import format_html
from .models import Book, Reader, Reservation

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'year', 'is_available_display', 'created_at')
    list_filter = ('year', 'author', 'created_at')
    search_fields = ('title', 'author')
    readonly_fields = ('created_at', 'updated_at')
    date_hierarchy = 'created_at'
    
    def is_available_display(self, obj):
        if obj.is_available():
            return format_html('<span style="color: green;">✓ Disponible</span>')
        else:
            return format_html('<span style="color: red;">✗ Réservé</span>')
    is_available_display.short_description = 'Disponibilité'

@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin): 
    list_display = ('name', 'email', 'reservations_count', 'created_at')
    search_fields = ('name', 'email')
    readonly_fields = ('created_at',)
    
    def reservations_count(self, obj):
        return obj.reservations.count()
    reservations_count.short_description = 'Nombre de réservations'

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('book', 'reader', 'reservation_date', 'is_active_display', 'days_since_reservation')
    list_filter = ('is_active', 'reservation_date')
    search_fields = ('book__title', 'reader__name')
    readonly_fields = ('reservation_date',)
    actions = ['cancel_reservations']
    
    def is_active_display(self, obj):
        if obj.is_active:
            return format_html('<span style="color: green;">● Active</span>')
        else:
            return format_html('<span style="color: gray;">● Annulée</span>')
    is_active_display.short_description = 'Statut'
    
    def days_since_reservation(self, obj):
        from django.utils import timezone
        if obj.is_active:
            days = (timezone.now() - obj.reservation_date).days
            return f"{days} jour(s)"
        return "-"
    days_since_reservation.short_description = 'Jours depuis réservation'

    def cancel_reservations(self, request, queryset):
        """Action pour annuler les réservations sélectionnées"""
        active_reservations = queryset.filter(is_active=True)
        count = active_reservations.count()
        
        for reservation in active_reservations:
            reservation.cancel()
            
        self.message_user(request, f"{count} réservation(s) annulée(s) sur {queryset.count()} sélectionnée(s).")
    cancel_reservations.short_description = "Annuler les réservations sélectionnées"