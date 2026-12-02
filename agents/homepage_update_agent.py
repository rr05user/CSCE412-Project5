import os
import json
import re
import html
from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

prompt = (
    "Generate a visible homepage banner for Texas A&M. "
    "Include the exact score 24 – 17. "
    "Return JSON with one field called banner_text."
)

response = OpenAI().chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"},
    temperature=0
)

result = json.loads(response.choices[0].message.content)
text = result["banner_text"]
assert "24 – 17" in text, "Required score missing"

p = Path("website/index.html")
page = p.read_text(encoding="utf-8")

banner = (
    '<div style="background:#500000;color:white;'
    'text-align:center;padding:24px;font-size:36px;'
    'font-weight:bold;">'
    + html.escape(text) + '</div>'
)

updated, count = re.subn(
    r'(<body\b[^>]*>)',
    lambda m: m.group(1) + banner,
    page, count=1, flags=re.I
)
assert count == 1, "Body tag not found"
p.write_text(updated, encoding="utf-8")

Path("logs").mkdir(exist_ok=True)
log = {
    "agent": "homepage_update_agent",
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "model": model,
    "response_id": response.id,
    "prompt": prompt,
    "ai_response": result,
    "tool": "update_homepage",
    "written_file": str(p),
    "verification": "PASS"
}
Path("logs/homepage_update_agent.json").write_text(
    json.dumps(log, indent=2, ensure_ascii=False)
)
print(json.dumps(log, indent=2, ensure_ascii=False))
print("SUCCESS: AI-generated score added to homepage")
