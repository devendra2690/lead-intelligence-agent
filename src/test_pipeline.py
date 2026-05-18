import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database import initialize_db
from classifier import filter
from extractor import parse
from notifier import send

# Mock results — simulating what Hunter would return
mock_results = [
    {
        'title': 'Looking for dehydrated food supplier for my export business - Mumbai',
        'snippet': 'We are a new food export company based in Mumbai looking for reliable manufacturers of dehydrated and processed food products. Need monthly supply. Contact Rajesh Shah at rajesh@foodexports.in or call 9876543210.',
        'url': 'https://indiamart.com/buyerlead/test001',
        'query': '"food exporter" looking for supplier India'
    },
    {
        'title': 'Setting up food processing unit in Pune - need vendors',
        'snippet': 'Starting a new food processing business in Pune. Looking for suppliers who can provide dehydrated vegetables and spices on contract basis. New to this industry, need guidance too.',
        'url': 'https://tradeindia.com/post/test002',
        'query': '"setting up food processing unit" supplier India'
    },
    {
        'title': 'Best dehydrated food brands in India 2025 - review article',
        'snippet': 'In this article we review the top dehydrated food brands available in India and compare their quality and pricing for consumers.',
        'url': 'https://foodblog.com/article/test003',
        'query': '"food startup" sourcing supplier India'
    }
]

print("Initializing database...")
initialize_db()

print("\nStep 1 — Running Classifier on mock data...")
leads = filter(mock_results)

print(f"\nStep 2 — Running Extractor on {len(leads)} classified leads...")
extracted = parse(leads)

print(f"\nStep 3 — Running Notifier...")
send(extracted)

print("\nTest complete.")