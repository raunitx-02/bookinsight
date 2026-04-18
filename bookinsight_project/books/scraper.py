import time
import requests
from bs4 import BeautifulSoup

def scrape_books(num_pages=3):
    base_url = "https://books.toscrape.com/catalogue/page-{}.html"
    detail_base_url = "https://books.toscrape.com/catalogue/"
    
    rating_map = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }
    
    all_books = []
    
    for page in range(1, num_pages + 1):
        print(f"Scraping page {page}...")
        url = base_url.format(page)
        
        try:
            response = requests.get(url)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching listing page {page}: {e}")
            continue
            
        soup = BeautifulSoup(response.text, 'html.parser')
        articles = soup.find_all('article', class_='product_pod')
        
        for article in articles:
            # Extract title
            h3 = article.find('h3')
            a_tag = h3.find('a') if h3 else None
            title = a_tag['title'] if a_tag and a_tag.has_attr('title') else "Unknown"
            print(f"Processing book: {title}")
            
            # Extract rating
            rating = None
            p_star = article.find('p', class_='star-rating')
            if p_star:
                for cls in p_star.get('class', []):
                    if cls in rating_map:
                        rating = rating_map[cls]
                        break
                        
            # Extract book_url
            a_first = article.find('a')
            href = a_first['href'] if a_first and a_first.has_attr('href') else ""
            href = href.replace("../", "")
            book_url = f"{detail_base_url}{href}"
            
            description = ""
            genre = "Unknown"
            
            # Fetch detail page
            time.sleep(0.3)
            try:
                detail_response = requests.get(book_url)
                detail_response.raise_for_status()
                detail_soup = BeautifulSoup(detail_response.text, 'html.parser')
                
                # Extract Description
                product_desc_header = detail_soup.find('div', id='product_description')
                if product_desc_header and product_desc_header.find_next_sibling('p'):
                    description = product_desc_header.find_next_sibling('p').text.strip()
                    
                # Extract Genre
                breadcrumb = detail_soup.find('ul', class_='breadcrumb')
                if breadcrumb:
                    li_items = breadcrumb.find_all('li')
                    if len(li_items) >= 3:
                        genre_item = li_items[2].find('a')
                        if genre_item:
                            genre = genre_item.text.strip()
                            
                # Extract Price and prepend to description
                price_p = detail_soup.find('p', class_='price_color')
                if price_p:
                    price = price_p.text.strip()
                    description = f"Price: {price} | {description}"
                    
            except requests.exceptions.RequestException as e:
                print(f"Error fetching detail page for {title}: {e}")
                
            all_books.append({
                'title': title,
                'rating': rating,
                'book_url': book_url,
                'description': description,
                'genre': genre,
                'author': "Unknown"  # As per instructions
            })
            
    return all_books

if __name__ == "__main__":
    books = scrape_books(3)
    print(f"Total books scraped: {len(books)}")
    if books:
        print(books[0])
