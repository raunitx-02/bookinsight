# 📚 BookInsight - AI-Powered Book Intelligence Platform

A full-stack web application with RAG-based AI integration that scrapes book data, generates AI insights, and enables intelligent question-answering.

## 🛠️ Tech Stack
- **Backend**: Django REST Framework, Python
- **Database**: SQLite (metadata), ChromaDB (vector embeddings)
- **Frontend**: ReactJS with React Router
- **AI**: Anthropic Claude API (claude-haiku-4-5-20251001)
- **Scraping**: BeautifulSoup + Requests (books.toscrape.com)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)

## ⚙️ Setup Instructions

### Backend
```bash
cd bookinsight_project
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
python manage.py migrate
python manage.py runserver 8000
```

### Initial Data
```bash
python manage.py initial_scrape
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## 🔌 API Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/books/ | List all books |
| GET | /api/books/:id/ | Book detail |
| GET | /api/books/:id/recommendations/ | Related books |
| POST | /api/books/upload/ | Upload a book manually |
| POST | /api/books/scrape/ | Scrape & save books |
| POST | /api/qa/ | Ask AI a question (RAG) |
| GET | /api/chat-history/ | Past Q&A history |

### Example POST /api/qa/
Request:
```json
{ "question": "What are some good mystery books?" }
```
Response:
```json
{
  "answer": "Based on the library, here are some mystery recommendations...",
  "sources": ["Book Title 1", "Book Title 2"]
}
```

## 💬 Sample Questions
- "What are some good mystery books?"
- "Recommend books similar to fiction"
- "What books have positive sentiment?"
- "Tell me about books with high ratings"
- "What fantasy books are available?"

## ✨ Features
- Automated book scraping from books.toscrape.com
- AI-generated summaries, genre classification, sentiment analysis
- RAG pipeline with semantic search (ChromaDB + sentence-transformers)
- Book recommendations based on genre similarity
- Chat history persistence
- Response caching to minimize API calls

## 📸 Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Book Detail
![Book Detail](screenshots/book-detail.png)

### Q&A Interface
![QA Interface](screenshots/qa-interface.png)
