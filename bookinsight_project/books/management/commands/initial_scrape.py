from django.core.management.base import BaseCommand
from books.scraper import scrape_books
from books.models import Book
from books.ai_service import generate_summary, classify_genre, analyze_sentiment
from books.rag_service import add_book_to_vector_store, is_book_indexed

class Command(BaseCommand):
    help = 'Scrape books and populate the database'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting scrape...')
        books = scrape_books(num_pages=3)
        saved = 0
        for b in books:
            if Book.objects.filter(title=b['title']).exists():
                continue
            book = Book.objects.create(
                title=b.get('title',''),
                author=b.get('author','Unknown'),
                rating=b.get('rating'),
                description=b.get('description',''),
                book_url=b.get('book_url',''),
                genre=b.get('genre',''),
            )
            desc = book.description or ''
            book.summary = generate_summary(book.title, book.author, desc)
            book.genre = book.genre or classify_genre(book.title, desc)
            book.sentiment = analyze_sentiment(desc)
            book.save()
            if not is_book_indexed(book.id):
                add_book_to_vector_store(book.id, book.title, book.author, desc, book.genre or '', book.summary or '')
            saved += 1
            self.stdout.write(f'Saved: {book.title}')
        self.stdout.write(f'Done! {saved} books saved.')
