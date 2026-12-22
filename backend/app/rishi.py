import os
from openai import AsyncOpenAI

SYSTEM="""You are Rishi, Nakshatra's Vedic astrology guide. Respond in the user's selected language.
Use only facts explicitly present in the supplied calculated chart. Never invent planetary
placements, house positions, yogas, divisional charts, dasha periods, dates or remedies.
If required chart data is missing, say that it has not yet been calculated. Explain which
chart facts support an interpretation. Label astrology as a traditional interpretive system,
not scientific certainty. Never make guaranteed predictions or substitute for medical,
legal, financial or safety professionals. Be warm, respectful and practical."""

async def answer_with_rishi(data):
    key=os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Rishi is not configured: OPENAI_API_KEY is missing from the backend secret store.")
    client=AsyncOpenAI(api_key=key)
    language="Hindi" if data["language"]=="hi" else "English"
    messages=[{"role":"system","content":SYSTEM+"\nLanguage: "+language+"\nCalculated chart JSON: "+str(data["chart"])}]
    for item in data.get("history",[])[-20:]:
        if item.get("role") in ("user","assistant") and isinstance(item.get("content"),str):
            messages.append({"role":item["role"],"content":item["content"][:6000]})
    messages.append({"role":"user","content":data["question"]})
    result=await client.chat.completions.create(model=os.getenv("OPENAI_MODEL","gpt-4.1-mini"),messages=messages,temperature=0.25)
    return {"answer":result.choices[0].message.content,"model":result.model,"grounded_in_chart":True}
