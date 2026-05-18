import os
import json
import anthropic
from dotenv import load_dotenv
from database import is_duplicate, save_seen_lead, save_lead

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

EXTRACT_PROMPT = """You are a contact data extractor for a business lead system.

Given a web search result about a potential business lead, extract
all available contact and requirement information.

Rules:
- If a field is not present in the text, return null for that field
- Do not invent or guess information that is not explicitly stated
- For how_to_connect, suggest the most direct action to reach this person
- Return ONLY valid JSON, no explanation, no markdown

Return exactly this structure:
{
  "name": "person's name or null",
  "company": "company name or null",
  "location": "city, state or null",
  "product_needed": "what they are looking for or null",
  "quantity": "quantity mentioned or null",
  "contact_email": "email if present or null",
  "contact_phone": "phone if present or null",
  "posted_date": "date posted if mentioned or null",
  "how_to_connect": "specific action to reach them"
}"""

def extract_single(lead):
    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            system=EXTRACT_PROMPT,
            messages=[{
                "role": "user",
                "content": f"""Extract contact details from this lead:

Title: {lead['title']}
Snippet: {lead['snippet']}
URL: {lead['url']}
Product context: {lead['classification']['product']}
Lead type: {lead['classification']['lead_type']}"""
            }]
        )

        text = response.content[0].text.strip()
        data = json.loads(text)
        data['source_url'] = lead['url']
        data['title'] = lead['title']
        data['confidence'] = lead['classification']['confidence']
        data['lead_type'] = lead['classification']['lead_type']
        data['reasoning'] = lead['classification']['reasoning']
        return data

    except json.JSONDecodeError:
        print(f"JSON parse error extracting: {lead['title']}")
        return None
    except Exception as e:
        print(f"Extraction error: {e}")
        return None

def parse(classified_leads):
    print(f"Extracting data from {len(classified_leads)} classified leads...")

    extracted = []

    for lead in classified_leads:
        url = lead['url']
        title = lead['title']

        # check database — skip if seen before
        if is_duplicate(url, title):
            print(f"  DUPLICATE skipped: {title[:60]}")
            continue

        print(f"  Extracting: {title[:60]}...")
        data = extract_single(lead)

        if data:
            # save to database
            save_seen_lead(url, title, data.get('product_needed', ''))
            save_lead(data)
            extracted.append(data)
            print(f"  Saved: {data.get('company') or data.get('name') or 'Unknown'} — {data.get('location') or 'location unknown'}")

    print(f"Extractor saved {len(extracted)} new leads.")
    return extracted