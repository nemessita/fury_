import asyncio
import aiohttp
import random
from bs4 import BeautifulSoup
from config import url_add

URL = url_add
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

async def fetch(session, url):
    try:
        async with session.get(url, headers=HEADERS, timeout=15) as response:
            if response.status == 200:
                return await response.text()
    except:
        pass
    return None

async def scrape():
    async with aiohttp.ClientSession() as session:
        content = await fetch(session, URL)
        if not content: return []
        
        soup = BeautifulSoup(content, 'html.parser')
        container = soup.find('ol', class_="cl-static-search-results")
        if not container: return []
        
        items = container.find_all('li', class_='cl-static-search-result')[:50]
        cars = []

        for item in items:
            try:
                url_link = item.find('a', href=True)['href']
                title = item.find('div', class_='title').text.strip()
                price = item.find('div', class_='price').text.strip()
                
                await asyncio.sleep(random.uniform(0.1, 0.3)) 
                
                detail_html = await fetch(session, url_link)
                img_url = None
                if detail_html:
                    detail_soup = BeautifulSoup(detail_html, 'html.parser')
                    img_tag = detail_soup.find('a', class_='thumb')
                    img_url = img_tag['href'] if img_tag else None

                cars.append({
                    'title': title, 'price': price, 
                    'url': url_link, 'image_path': img_url
                })
            except:
                continue
        return cars