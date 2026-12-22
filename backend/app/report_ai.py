import json
import os
from openai import AsyncOpenAI

TOPICS=[
"Chart foundations and birth data","Ascendant and temperament","Moon sign and Nakshatra","Sun and planetary placements",
"House-by-house interpretation","Navamsa and partnership themes","Vimshottari Mahadasha timeline","Antardasha sequence and timing",
"Career and vocation","Education and skills","Relationships and partnership","Family and home",
"Resources and financial habits","Personal strengths and growth","Practical reflection and glossary"
]

SYSTEM="""You are the report-writing engine for Nakshatra, a Vedic astrology product.
Write respectful, specific, readable traditional Jyotish interpretations in the requested language.
Use ONLY the supplied calculated chart facts. Never invent placements, yogas, divisional charts,
dasha periods, dates, transits, remedies or strengths not present in the chart. If a topic's required
calculation is absent, clearly say it is not calculated in this report and do not guess.
Avoid repeated filler, recycled paragraphs, certainty claims and deterministic predictions.
Astrology is a traditional interpretive framework, not scientific certainty or professional medical,
legal or financial advice. Output strict JSON only: {"pages":[{"page":number,"title":string,"content":string}]}.
Each page must be a distinct 130-180 word standalone page, with a clear focus and practical reflective
questions. Do not refer to other pages or say "as mentioned above"."""

async def generate_report_pages(data):
    key=os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("PDF narrative generation requires OPENAI_API_KEY in backend secrets.")
    client=AsyncOpenAI(api_key=key)
    total=max(0,data["pages"]-1)
    result=[]
    for start in range(0,total,5):
        batch=[]
        for offset in range(start,min(start+5,total)):
            topic=TOPICS[offset%len(TOPICS)]
            batch.append({"page":offset+2,"topic":topic})
        prompt={
            "language":"Hindi" if data.get("language")=="hi" else "English",
            "report_name":data["name"],
            "birth_details":{"date":str(data["birth_date"]),"time":str(data["birth_time"]),"place":data["place"]},
            "calculated_chart":data["chart"],
            "pages_to_write":batch,
            "instruction":"Write each requested page with distinct, chart-grounded content. Include relevant calculated facts by name and value. If a requested theme depends on absent chart calculations, disclose the limitation."
        }
        response=await client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL","gpt-4.1-mini"),
            messages=[{"role":"system","content":SYSTEM},{"role":"user","content":json.dumps(prompt,ensure_ascii=False,default=str)}],
            temperature=0.35,
            response_format={"type":"json_object"},
            max_tokens=4500
        )
        try:
            parsed=json.loads(response.choices[0].message.content)
            pages=parsed["pages"]
            expected={x["page"] for x in batch}
            if len(pages)!=len(batch) or {x["page"] for x in pages}!=expected:
                raise ValueError("AI report batch did not return the requested page numbers.")
            seen_titles=set()
            for page in pages:
                title=page.get("title")
                body=page.get("content")
                if not isinstance(title,str) or not title.strip() or not isinstance(body,str):
                    raise ValueError("AI report page is missing a title or body.")
                words=body.split()
                if len(words)<65 or len(words)>260:
                    raise ValueError("AI report page content is too short or too long.")
                normalized=title.strip().casefold()
                if normalized in seen_titles:
                    raise ValueError("AI report batch repeated a page title.")
                seen_titles.add(normalized)
            result.extend(sorted(pages,key=lambda x:x["page"]))
        except Exception as exc:
            raise RuntimeError(f"Report content validation failed for pages {start+2}-{start+len(batch)+1}.") from exc
    return result
