"""Analyze the saved product page HTML"""
from bs4 import BeautifulSoup

soup = BeautifulSoup(open('product_page_test.html', encoding='utf-8').read(), 'lxml')

print("=== Looking for 'About this item' ===")
about = soup.find(string=lambda t: t and 'About this item' in str(t))
print(f"Found 'About this item': {about is not None}")

if about:
    parent = about.find_parent('div')
    if parent:
        lis = parent.find_all('li', limit=15)
        print(f"Found {len(lis)} <li> elements near 'About this item'\n")
        for i, li in enumerate(lis, 1):
            text = li.text.strip()
            if text and len(text) > 15:
                print(f"  {i}. {text[:100]}...")

print("\n=== Searching for ul elements with li children ===")
uls = soup.find_all('ul', limit=50)
for ul in uls:
    lis = ul.find_all('li', recursive=False)
    if len(lis) >= 3:  # At least 3 features
        # Check if these look like product features
        sample_text = lis[0].text.strip() if lis else ""
        if len(sample_text) > 20 and 'customer' not in sample_text.lower():
            print(f"\nFound promising <ul> with {len(lis)} items:")
            for i, li in enumerate(lis[:3], 1):
                print(f"  {i}. {li.text.strip()[:80]}...")
