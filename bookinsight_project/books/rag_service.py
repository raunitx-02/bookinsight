import os
import chromadb
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import anthropic

load_dotenv(os.path.join(os.path.dirname(__file__), '../../.env'))

# Initialize globally (lazy loading)
_model = None
_client = None
_collection = None

anthropic_client = anthropic.Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY", "")
)

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def get_collection():
    global _client, _collection
    if _collection is None:
        # Saving db relative to where the command is primarily run. 
        # "./chroma_db" will usually fall in the bookinsight_project root since manage.py runs there.
        _client = chromadb.PersistentClient(path="./chroma_db")
        _collection = _client.get_or_create_collection("books_collection")
    return _collection

def add_book_to_vector_store(book_id, title, author, description, genre, summary):
    try:
        # Fallback empty string if None
        description_text = description[:500] if description else ""
        summary_text = summary if summary else ""
        
        chunk1 = f"Title: {title}\nAuthor: {author}\nGenre: {genre}\nDescription: {description_text}"
        chunk2 = f"Title: {title}\nGenre: {genre}\nSummary: {summary_text}"
        
        model = get_model()
        collection = get_collection()
        
        emb1 = model.encode(chunk1).tolist()
        emb2 = model.encode(chunk2).tolist()
        
        collection.add(
            ids=[f"book_{book_id}_chunk1", f"book_{book_id}_chunk2"],
            embeddings=[emb1, emb2],
            documents=[chunk1, chunk2],
            metadatas=[
                {"book_id": str(book_id), "title": title},
                {"book_id": str(book_id), "title": title}
            ]
        )
    except Exception as e:
        print(f"Error adding book {book_id} to vector store: {e}")

def query_books(question, n_results=3):
    try:
        model = get_model()
        collection = get_collection()
        
        embedding = model.encode(question).tolist()
        results = collection.query(query_embeddings=[embedding], n_results=n_results)
        
        out = []
        if not results["ids"] or len(results["ids"]) == 0 or not results["ids"][0]:
            return out
            
        metadatas = results["metadatas"][0]
        documents = results["documents"][0]
        distances = results.get("distances", [[]])[0] if results.get("distances") else [0.0] * len(metadatas)
        
        for i in range(len(metadatas)):
            out.append({
                "book_id": metadatas[i]["book_id"],
                "text": documents[i],
                "distance": distances[i] if i < len(distances) else 0.0
            })
            
        return out
    except Exception as e:
        print(f"Error querying books: {e}")
        return []

def generate_rag_answer(question, context_chunks, all_books):
    try:
        context_texts = [chunk["text"] for chunk in context_chunks]
        context_str = "\n\n---\n\n".join(context_texts)
        
        seen_ids = set()
        source_titles = []
        
        for chunk in context_chunks:
            book_id = str(chunk["book_id"])
            if book_id not in seen_ids:
                seen_ids.add(book_id)
                # Map book_id to title from all_books (handles both dict and ORM model objects)
                title = "Unknown Book"
                for b in all_books:
                    b_id = str(b.id) if hasattr(b, 'id') else str(b.get('id', ''))
                    if b_id == book_id:
                        title = getattr(b, 'title', b.get('title', 'Unknown Book'))
                        break
                source_titles.append(title)
                
        prompt = f"""You are a helpful book assistant. Answer the question based on the book information provided.

Context:
{context_str}

Question: {question}

Provide a helpful answer and mention the relevant book titles as sources."""

        response = anthropic_client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=600,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        return {
            "answer": response.content[0].text,
            "sources": source_titles
        }
    except Exception as e:
        print(f"Error generating RAG answer: {e}")
        return {"answer": "Sorry, I could not generate an answer.", "sources": []}

def is_book_indexed(book_id):
    try:
        collection = get_collection()
        results = collection.get(ids=[f"book_{book_id}_chunk1"])
        return len(results.get("ids", [])) > 0
    except Exception as e:
        print(f"Error checking if book {book_id} is indexed: {e}")
        return False
