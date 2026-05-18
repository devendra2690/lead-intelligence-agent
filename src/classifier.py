import os
import json
import anthropic
import yaml
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def load_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def build_system_prompt(config):
    offerings = ', '.join(config['your_business']['offerings'])
    target_types = '\n    - '.join(config['target_leads']['types'])
    exclude = '\n    - '.join(config['target_leads']['exclude'])

    return f"""You are a lead classifier for Atlas AgroFood Private Limited,
a food processing and manufacturing company based in Maharashtra, India.
They specialize in: {offerings}.

Your job is to read a web search result and decide if it represents
a genuine business lead — meaning a person or company that could
potentially need Atlas AgroFood's products or services.

A REAL LEAD looks like:
    - {target_types}

NOT A LEAD:
    - {exclude}

Respond ONLY in valid JSON. No explanation. No preamble. No markdown.
{{
  "is_lead": true or false,
  "confidence": 0.0 to 1.0,
  "lead_type": "buyer" | "distributor" | "new_entrant" | "exporter" | "unknown",
  "product": "what product or service they likely need",
  "reasoning": "one sentence explanation"
}}"""

def classify_single(result, system_prompt):
    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=system_prompt,
            messages=[{
                "role": "user",
                "content": f"""Classify this search result:

Title: {result['title']}
Snippet: {result['snippet']}
URL: {result['url']}
Found via query: {result['query']}"""
            }]
        )

        text = response.content[0].text.strip()
        return json.loads(text)

    except json.JSONDecodeError:
        print(f"JSON parse error on result: {result['title']}")
        return {"is_lead": False, "confidence": 0, "reasoning": "parse error"}
    except Exception as e:
        print(f"Classification error: {e}")
        return {"is_lead": False, "confidence": 0, "reasoning": str(e)}

def filter(raw_results):
    config = load_config()
    system_prompt = build_system_prompt(config)
    threshold = config['search']['confidence_threshold']

    print(f"Classifying {len(raw_results)} raw results...")

    leads = []
    for i, result in enumerate(raw_results):
        print(f"  [{i+1}/{len(raw_results)}] {result['title'][:60]}...")
        judgment = classify_single(result, system_prompt)

        if judgment.get('is_lead') and judgment.get('confidence', 0) >= threshold:
            result['classification'] = judgment
            leads.append(result)
            print(f"  LEAD ({judgment['confidence']}) — {judgment['reasoning']}")
        else:
            print(f"  dropped ({judgment.get('confidence', 0)}) — {judgment.get('reasoning', '')}")

    print(f"Classifier kept {len(leads)} leads from {len(raw_results)} results.")
    return leads