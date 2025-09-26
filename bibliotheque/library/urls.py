from django.urls import path
from . import views
from .views import BookCreateView, BookUpdateView, BookDeleteView, ReaderCreateView, ReaderUpdateView, ReaderDeleteView

app_name = 'library'

urlpatterns = [
    path('', views.index, name='index'),
    path('books/', views.book_list, name='book_list'),
    path('books/<int:book_id>/', views.book_detail, name='book_detail'),
    path('books/create/', BookCreateView.as_view(), name='book_create'),
    path('books/<int:pk>/update/', BookUpdateView.as_view(), name='book_update'),
    path('books/<int:pk>/delete/', BookDeleteView.as_view(), name='book_delete'),
    
    path('readers/', views.reader_list, name='reader_list'),
    path('readers/<int:reader_id>/', views.reader_detail, name='reader_detail'),
    path('readers/create/', ReaderCreateView.as_view(), name='reader_create'),
    path('readers/<int:pk>/update/', ReaderUpdateView.as_view(), name='reader_update'),
    path('readers/<int:pk>/delete/', ReaderDeleteView.as_view(), name='reader_delete'),
    
    path('reservations/', views.reservation_list, name='reservation_list'),
    path('reserve/<int:book_id>/', views.reserve_book, name='reserve_book'),
    path('cancel-reservation/<int:reservation_id>/', views.cancel_reservation, name='cancel_reservation'),
]