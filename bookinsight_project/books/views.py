from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Book, ChatHistory
from .serializers import BookSerializer, BookListSerializer, ChatHistorySerializer
from .scraper import scrape_books
from .ai_service import generate_summary, classify_genre, analyze_sentiment, get_recommendations
from .rag_service import add_book_to_vector_store, query_books, generate_rag_answer, is_book_indexed

@api_view(['GET'])
def list_books(request):
    books = Book.objects.all().order_by('-created_at')
    serializer = BookListSerializer(books, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def book_detail(request, pk):
    try:
        book = Book.objects.get(pk=pk)
        serializer = BookSerializer(book)
        return Response(serializer.data)
    except Book.DoesNotExist:
        return Response({'error': 'Book not found'}, status=404)

@api_view(['GET'])
def book_recommendations(request, pk):
    try:
        book = Book.objects.get(pk=pk)
        all_books = list(Book.objects.exclude(pk=pk).values('id', 'title', 'genre'))
        recommendations = get_recommendations(book.title, book.genre, all_books)
        rec_ids = [b['id'] for b in all_books if b['title'] in recommendations]
        rec_books = Book.objects.filter(id__in=rec_ids)[:3]
        serializer = BookListSerializer(rec_books, many=True)
        return Response(serializer.data)
    except Book.DoesNotExist:
        return Response({'error': 'Book not found'}, status=404)

@api_view(['POST'])
def upload_book(request):
    data = request.data
    book = Book.objects.create(
        title=data.get('title', ''),
        author=data.get('author', 'Unknown'),
        rating=data.get('rating'),
        description=data.get('description', ''),
        book_url=data.get('book_url', 'https://books.toscrape.com'),
        genre=data.get('genre', ''),
    )
    desc = book.description or ''
    book.summary = generate_summary(book.title, book.author, desc)
    book.genre = book.genre or classify_genre(book.title, desc)
    book.sentiment = analyze_sentiment(desc)
    book.save()
    add_book_to_vector_store(book.id, book.title, book.author, desc, book.genre or '', book.summary or '')
    return Response(BookSerializer(book).data, status=201)

@api_view(['POST'])
def scrape_and_save(request):
    try:
        scraped = scrape_books(num_pages=2)
        saved_count = 0
        for b in scraped:
            if Book.objects.filter(title=b['title']).exists():
                continue
            book = Book.objects.create(
                title=b.get('title', ''),
                author=b.get('author', 'Unknown'),
                rating=b.get('rating'),
                description=b.get('description', ''),
                book_url=b.get('book_url', ''),
                genre=b.get('genre', ''),
            )
            desc = book.description or ''
            book.summary = generate_summary(book.title, book.author, desc)
            book.genre = book.genre or classify_genre(book.title, desc)
            book.sentiment = analyze_sentiment(desc)
            book.save()
            if not is_book_indexed(book.id):
                add_book_to_vector_store(book.id, book.title, book.author, desc, book.genre or '', book.summary or '')
            saved_count += 1
        return Response({'message': f'Successfully scraped and saved {saved_count} books.'})
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['POST'])
def qa_endpoint(request):
    question = request.data.get('question', '')
    if not question:
        return Response({'error': 'Question is required'}, status=400)
    try:
        chunks = query_books(question, n_results=3)
        all_books = list(Book.objects.values('id', 'title'))
        result = generate_rag_answer(question, chunks, all_books)
        ChatHistory.objects.create(
            question=question,
            answer=result['answer'],
            sources=', '.join(result['sources'])
        )
        return Response(result)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
def chat_history(request):
    history = ChatHistory.objects.all().order_by('-created_at')[:20]
    serializer = ChatHistorySerializer(history, many=True)
    return Response(serializer.data)
