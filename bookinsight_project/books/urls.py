from django.urls import path
from . import views

urlpatterns = [
    path('books/', views.list_books),
    path('books/<int:pk>/', views.book_detail),
    path('books/<int:pk>/recommendations/', views.book_recommendations),
    path('books/upload/', views.upload_book),
    path('books/scrape/', views.scrape_and_save),
    path('qa/', views.qa_endpoint),
    path('chat-history/', views.chat_history),
]
