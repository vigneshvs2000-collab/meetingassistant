import re
from collections import Counter
from .config import OPENAI_API_KEY, OPENAI_MODEL

def _local_analysis(transcript):
    text = re.sub(r"\s+", " ", transcript).strip()
    sentences = re.split(r"(?<=[.!?])\s+|(?<=\])\s+", text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    summary = "\n".join(f"• {s}" for s in sentences[:8]) or "No substantial transcript text was found."
    decision_words = ("decided", "agreed", "approved", "finalised", "finalized", "confirmed", "decision")
    decisions = [s for s in sentences if any(w in s.lower() for w in decision_words)]
    task_words = (" will ", " should ", " need to ", " must ", " responsible for ", " action item")
    tasks = [s for s in sentences if any(w in f" {s.lower()} " for w in task_words)]
    return summary, "\n".join(f"• {s}" for s in decisions) or "No explicit decisions detected.", \
           "\n".join(f"• {s}" for s in tasks) or "No clear action items detected."

def analyse_meeting(transcript):
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            prompt = """Analyse this meeting transcript. Return clearly labelled sections:
MEETING SUMMARY, KEY DISCUSSIONS, DECISIONS, ACTION ITEMS.
For each action item include owner and deadline only if explicitly stated; otherwise write Not specified.
Do not invent facts. Preserve names and dates. The transcript may contain multiple languages.
TRANSCRIPT:
""" + transcript[:100000]
            response = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[{"role":"system","content":"You are a careful meeting secretary. Never invent details."},
                          {"role":"user","content":prompt}],
                temperature=0.2)
            result = response.choices[0].message.content or ""
            return result, _extract_section(result, "DECISIONS"), _extract_section(result, "ACTION ITEMS")
        except Exception as exc:
            local = _local_analysis(transcript)
            return local[0] + f"\n\n[AI enhancement unavailable: {exc}]", local[1], local[2]
    return _local_analysis(transcript)

def _extract_section(text, heading):
    match = re.search(rf"{heading}\s*:?\s*(.*?)(?=\n[A-Z][A-Z ]{{2,}}\s*:?\s*|\Z)", text, re.I | re.S)
    return match.group(1).strip() if match else "See full summary above."

def chat_about_meeting(transcript, question):
    if not OPENAI_API_KEY:
        return ("For transcript-grounded AI chat, set OPENAI_API_KEY and restart MeetingMate AI. "
                "You can still search and review the full transcript locally. "
                "No answer has been generated because a language-model API key is not configured.")
    from openai import OpenAI
    client = OpenAI(api_key=OPENAI_API_KEY)
    response = client.chat.completions.create(
        model=OPENAI_MODEL, temperature=0.2,
        messages=[
            {"role":"system","content":"Answer only from the supplied meeting transcript. If information is absent, say so. Do not invent."},
            {"role":"user","content":f"TRANSCRIPT:\n{transcript[:100000]}\n\nQUESTION:\n{question}"}
        ])
    return response.choices[0].message.content or "No response."
