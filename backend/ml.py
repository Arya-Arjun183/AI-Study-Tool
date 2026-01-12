from transformers import pipeline
import threading

# We'll load pipelines lazily and reuse them.
_model_lock = threading.Lock()
_summarizer = None
_qg = None

def _load_models():
    global _summarizer, _qg
    with _model_lock:
        if _summarizer is None:
            _summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
        if _qg is None:
            # question generation using a small T5-based model
            _qg = pipeline("text2text-generation", model="valhalla/t5-small-qg-prepend")

def summarize_text(text: str, max_length: int = 150) -> str:
    _load_models()
    # chunk if too long (very naive)
    if len(text) > 5000:
        text = text[:5000]
    res = _summarizer(text, max_length=max_length, min_length=30, do_sample=False)
    return res[0]['summary_text']

def generate_questions(text: str, num_questions: int = 5):
    _load_models()
    # prepare prompt for qg model
    prompt = "generate questions: " + (text[:3000])
    out = _qg(prompt, max_length=64, num_return_sequences=1)
    decoded = out[0]['generated_text']
    # naive split by question marks and newlines
    candidates = [q.strip() for q in decoded.replace('\n', '?').split('?') if q.strip()]
    questions = []
    for c in candidates:
        q = c
        if not q.endswith('?'):
            q = q.strip() + '?'
        questions.append(q)
        if len(questions) >= num_questions:
            break
    if not questions:
        # fallback: ask about top sentences
        sents = text.split('.')[:num_questions]
        questions = [s.strip() + '?' for s in sents if s.strip()]
    return questions
