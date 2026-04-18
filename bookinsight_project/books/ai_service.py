import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

import anthropic

client = anthropic.Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

_cache = {}

def generate_summary(title, author, description):
    cache_key = f"summary_{title}"
    if cache_key in _cache:
        return _cache[cache_key]
        
    prompt = f"Give a 3-4 sentence summary of the book titled '{title}' by {author}. Description: {description[:300]}. Be concise."
    
    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=500,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        text = response.content[0].text
        _cache[cache_key] = text
        return text
    except Exception as e:
        return f"A book titled {title} by {author}."

def classify_genre(title, description):
    cache_key = f"genre_{title}"
    if cache_key in _cache:
        return _cache[cache_key]
        
    prompt = f"Classify this book into exactly ONE genre word. Choose from: Fiction, Mystery, Romance, Science, History, Fantasy, Thriller, Horror, Biography, Children. Book: '{title}'. Description: {description[:200]}. Reply with only the single genre word."
    
    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=500,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        text = response.content[0].text.strip()
        _cache[cache_key] = text
        return text
    except Exception as e:
        return "Fiction"

def analyze_sentiment(description):
    cache_key = f"sentiment_{description[:50]}"
    if cache_key in _cache:
        return _cache[cache_key]
        
    prompt = f"Analyze the sentiment of this book description in one word. Choose from: Positive, Negative, Neutral, Mixed. Description: {description[:300]}. Reply with only one word."
    
    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=500,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        text = response.content[0].text.strip()
        _cache[cache_key] = text
        return text
    except Exception as e:
        return "Neutral"

def get_recommendations(title, genre, all_books_list):
    same_genre = []
    others = []
    
    for book in all_books_list:
        if book.get('title') == title:
            continue
            
        if book.get('genre') == genre:
            same_genre.append(book)
        else:
            others.append(book)
            
    recommendations = same_genre + others
    return recommendations[:3]
