from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Book, Reader, Reservation
from django.contrib import messages
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin


def index(request):
    """Page d'accueil avec statistiques"""
    books_count = Book.objects.count()
    readers_count = Reader.objects.count()
    active_reservations_count = Reservation.objects.filter(is_active=True).count()
    recent_books = Book.objects.order_by('-created_at')[:5]
    recent_reservations = Reservation.objects.order_by('-reservation_date')[:5]
    
    context = {
        'books_count': books_count,
        'readers_count': readers_count,
        'active_reservations_count': active_reservations_count,
        'recent_books': recent_books,
        'recent_reservations': recent_reservations,
    }
    return render(request, 'library/index.html', context)

def book_list(request):
    """Liste tous les livres avec filtre de recherche"""
    books = Book.objects.all()
    
    # Filtre par recherche
    query = request.GET.get('q')
    if query:
        books = books.filter(
            Q(title__icontains=query) | 
            Q(author__icontains=query)
        )
    
    # Filtre par année
    year = request.GET.get('year')
    if year:
        books = books.filter(year=year)
    
    # Récupérer les années disponibles pour le filtre
    available_years = Book.objects.values_list('year', flat=True).distinct().order_by('-year')
    
    context = {
        'books': books,
        'query': query or '',
        'year': year or '',
        'available_years': available_years,
    }
    return render(request, 'library/book_list.html', context)

def book_detail(request, **kwargs):
    """Détail d'un livre"""
    # Récupérer l'ID du livre depuis les paramètres
    book_id = kwargs.get('pk') or kwargs.get('book_id')
    book = get_object_or_404(Book, id=book_id)
    reservations = book.reservations.all().order_by('-reservation_date')
    
    context = {
        'book': book,
        'reservations': reservations,
    }
    return render(request, 'library/book_detail.html', context)

def reader_list(request):
    """Liste tous les lecteurs"""
    readers = Reader.objects.all()
    return render(request, 'library/reader_list.html', {'readers': readers})

def reader_detail(request, **kwargs):
    """Détail d'un lecteur"""
    # Récupérer l'ID du lecteur depuis les paramètres
    reader_id = kwargs.get('pk') or kwargs.get('reader_id')
    reader = get_object_or_404(Reader, id=reader_id)
    reservations = reader.reservations.all().order_by('-reservation_date')
    
    context = {
        'reader': reader,
        'reservations': reservations,
    }
    return render(request, 'library/reader_detail.html', context)

def reservation_list(request):
    """Liste toutes les réservations"""
    reservations = Reservation.objects.all().order_by('-reservation_date')
    return render(request, 'library/reservation_list.html', {'reservations': reservations})

def reserve_book(request, book_id):
    """Réserver un livre"""
    book = get_object_or_404(Book, id=book_id)
    
    if not book.is_available():
        messages.error(request, "Ce livre est déjà réservé.")
        return redirect('library:book_list')
    
    if request.method == 'POST':
        reader_name = request.POST.get('reader_name')
        reader_email = request.POST.get('reader_email')
        
        if not reader_name or not reader_email:
            messages.error(request, "Veuillez remplir tous les champs.")
            return render(request, 'library/reserve_book.html', {'book': book})
        
        # Créer ou récupérer le lecteur
        reader, created = Reader.objects.get_or_create(
            email=reader_email,
            defaults={'name': reader_name}
        )
        
        # Si le lecteur existe déjà mais avec un nom différent, mettre à jour le nom
        if not created and reader.name != reader_name:
            reader.name = reader_name
            reader.save()
        
        # Créer la réservation
        reservation = Reservation(book=book, reader=reader)
        try:
            reservation.save()
            messages.success(request, f"Le livre '{book.title}' a été réservé avec succès!")
            return redirect('library:reservation_list')
        except Exception as e:
            messages.error(request, f"Erreur lors de la réservation: {str(e)}")
    
    return render(request, 'library/reserve_book.html', {'book': book})

def cancel_reservation(request, reservation_id):
    """Annuler une réservation"""
    reservation = get_object_or_404(Reservation, id=reservation_id)
    
    if reservation.is_active:
        reservation.cancel()
        messages.success(request, "Réservation annulée avec succès!")
    else:
        messages.error(request, "Cette réservation est déjà annulée.")
    
    return redirect('library:reservation_list')

# Vues CRUD pour les livres
class BookCreateView(CreateView):
    model = Book
    template_name = 'library/book_form.html'
    fields = ['title', 'author', 'year']
    success_url = reverse_lazy('library:book_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Livre créé avec succès!")
        return super().form_valid(form)

class BookUpdateView(UpdateView):
    model = Book
    template_name = 'library/book_form.html'
    fields = ['title', 'author', 'year']
    success_url = reverse_lazy('library:book_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Livre modifié avec succès!")
        return super().form_valid(form)

class BookDeleteView(DeleteView):
    model = Book
    template_name = 'library/book_confirm_delete.html'
    success_url = reverse_lazy('library:book_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Livre supprimé avec succès!")
        return super().delete(request, *args, **kwargs)

# Vues CRUD pour les lecteurs
class ReaderCreateView(CreateView):
    model = Reader
    template_name = 'library/reader_form.html'
    fields = ['name', 'email']
    success_url = reverse_lazy('library:reader_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Lecteur créé avec succès!")
        return super().form_valid(form)

class ReaderUpdateView(UpdateView):
    model = Reader
    template_name = 'library/reader_form.html'
    fields = ['name', 'email']
    success_url = reverse_lazy('library:reader_list')
    
    def form_valid(self, form):
        messages.success(self.request, "Lecteur modifié avec succès!")
        return super().form_valid(form)

class ReaderDeleteView(DeleteView):
    model = Reader
    template_name = 'library/reader_confirm_delete.html'
    success_url = reverse_lazy('library:reader_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Lecteur supprimé avec succès!")
        return super().delete(request, *args, **kwargs)
    
def reserve_book(request, book_id):
    """Réserver un livre"""
    book = get_object_or_404(Book, id=book_id)
    
    # Vérifier si le livre est disponible
    if not book.is_available():
        messages.error(request, f"❌ Le livre '{book.title}' est déjà réservé.")
        return redirect('library:book_list')
    
    if request.method == 'POST':
        reader_name = request.POST.get('reader_name', '').strip()
        reader_email = request.POST.get('reader_email', '').strip().lower()
        
        # Validation des champs
        if not reader_name or not reader_email:
            messages.error(request, "❌ Veuillez remplir tous les champs obligatoires.")
            return render(request, 'library/reserve_book.html', {
                'book': book,
                'reader_name': reader_name,
                'reader_email': reader_email
            })
        
        # Validation de l'email
        if '@' not in reader_email or '.' not in reader_email:
            messages.error(request, "❌ Veuillez entrer une adresse email valide.")
            return render(request, 'library/reserve_book.html', {
                'book': book,
                'reader_name': reader_name,
                'reader_email': reader_email
            })
        
        try:
            # Créer ou récupérer le lecteur
            reader, created = Reader.objects.get_or_create(
                email=reader_email,
                defaults={'name': reader_name}
            )
            
            # Si le lecteur existe déjà mais avec un nom différent, mettre à jour le nom
            if not created and reader.name != reader_name:
                reader.name = reader_name
                reader.save()
                messages.info(request, f"📝 Votre nom a été mis à jour de '{reader.name}' à '{reader_name}'.")
            
            # Créer la réservation
            reservation = Reservation(book=book, reader=reader)
            reservation.save()
            
            messages.success(request, f"✅ Le livre '{book.title}' a été réservé avec succès pour {reader_name}!")
            return redirect('library:reservation_list')
            
        except Exception as e:
            messages.error(request, f"❌ Erreur lors de la réservation: {str(e)}")
            return render(request, 'library/reserve_book.html', {
                'book': book,
                'reader_name': reader_name,
                'reader_email': reader_email
            })
    
    # GET request - afficher le formulaire
    return render(request, 'library/reserve_book.html', {'book': book})