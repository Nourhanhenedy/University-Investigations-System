"""Multi-source legal RAG for the university investigations system.

Legal sources (Egypt):
  1. لائحة الجامعة الداخلية والسياسات            -> students + employees + faculty (most specific)
  2. قانون الجامعات الخاصة والأهلية 12/2009 ولائحته التنفيذية
       - أحكام الطلاب                              -> students
       - أحكام العاملين وأعضاء هيئة التدريس        -> employees + faculty
  3. قانون العمل رقم 14 لسنة 2025 (ساري من 1/9/2025، ألغى القانون 12/2003) -> employees + faculty
  4. قانون الخدمة المدنية رقم 81 لسنة 2016       -> employees governed by it only (e.g. seconded gov staff)

Precedence rule used for ranking and in the LLM prompt:
  internal bylaw/policy (if not contradicting law) > special law (private universities) > general law (labor / civil service).
"""

from __future__ import annotations

import importlib
import io
import json
import math
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from typing import Any

# ---------------------------------------------------------------------------
# Legal source registry
# ---------------------------------------------------------------------------
STUDENT, EMPLOYEE, FACULTY = "student", "employee", "faculty"

LEGAL_SOURCES: dict[str, dict[str, Any]] = {
    "uni_bylaw": {
        "name_ar": "لائحة الجامعة الداخلية والسياسات",
        "name_en": "University bylaw & policies",
        "audience": {STUDENT, EMPLOYEE, FACULTY},
        "level": 1,          # 1 = most specific
        "weight": 1.25,
    },
    "pu_law_students": {
        "name_ar": "قانون الجامعات الخاصة والأهلية رقم 12 لسنة 2009 ولائحته التنفيذية (الطلاب)",
        "name_en": "Private & National Universities Law 12/2009 (students)",
        "audience": {STUDENT},
        "level": 2,
        "weight": 1.12,
    },
    "pu_law_staff": {
        "name_ar": "قانون الجامعات الخاصة والأهلية رقم 12 لسنة 2009 ولائحته التنفيذية (العاملون وأعضاء هيئة التدريس)",
        "name_en": "Private & National Universities Law 12/2009 (staff)",
        "audience": {EMPLOYEE, FACULTY},
        "level": 2,
        "weight": 1.12,
    },
    "labor_law": {
        "name_ar": "قانون العمل رقم 14 لسنة 2025",
        "name_en": "Labour Law No. 14 of 2025",
        "audience": {EMPLOYEE, FACULTY},
        "level": 3,
        "weight": 1.0,
    },
    "civil_service": {
        "name_ar": "قانون الخدمة المدنية رقم 81 لسنة 2016",
        "name_en": "Civil Service Law No. 81 of 2016",
        "audience": {EMPLOYEE},
        "level": 3,
        "weight": 0.95,
        "note": "يُطبق فقط على العاملين الخاضعين له (مثل المنتدبين من جهات حكومية)",
    },
}

# Structured regulations table (penalty matrix) is treated as part of the internal bylaw.
REGULATION_SOURCE_ID = "uni_bylaw"

DECISION_OPTIONS_AR = ["حفظ", "استيفاء بيانات", "إحالة للتحقيق", "إحالة عاجلة", "تحويل لجهة أخرى"]

# ---------------------------------------------------------------------------
# Text normalisation
# ---------------------------------------------------------------------------
_AR_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u0640]")  # incl. tatweel
_NON_WORD = re.compile(r"[^\w\u0600-\u06FF]+")
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

_AR_ORDINALS = (
    "الأولى|الاولى|الثانية|الثالثة|الرابعة|الخامسة|السادسة|السابعة|الثامنة|التاسعة|العاشرة|"
    "الحادية عشرة|الثانية عشرة|الثالثة عشرة|الرابعة عشرة|الخامسة عشرة"
)
# Matches: مادة 12 / المادة (12) / مادة ١٢ مكرر / المادة الأولى / Article 5 / Art. 5
_ARTICLE_HEAD = (
    r"(?:مادة|المادة|Article|Art\.)\s*[\(\[]?\s*(?:[\d٠-٩]+|" + _AR_ORDINALS + r")\s*[\)\]]?"
    r"(?:\s*(?:مكرر(?:ا|اً)?|bis)(?:\s*[\(\[]?[أا-ي\d]?[\)\]]?)?)?"
)
_ARTICLE_SPLIT = re.compile(r"(?=^\s*" + _ARTICLE_HEAD + r")", re.IGNORECASE | re.MULTILINE)
_ARTICLE_MATCH = re.compile(r"^\s*(" + _ARTICLE_HEAD + r")", re.IGNORECASE)

_STOP_WORDS = {
    "في", "من", "على", "إلى", "الى", "عن", "مع", "أو", "او", "و", "تم", "التي", "الذي",
    "هذا", "هذه", "تمت", "ضد", "كل", "أي", "اي", "بعد", "قبل", "أثناء", "اثناء", "داخل",
    "the", "and", "or", "in", "on", "at", "to", "for", "of", "with", "by", "is", "was", "a", "an",
}
_STOP_WORDS_NORM: set[str] = set()


def normalize_text(text: str) -> str:
    """Normalize Arabic and English text for resilient keyword matching."""
    t = _AR_DIACRITICS.sub("", text.lower()).translate(_AR_DIGITS)
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    t = t.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return t


_STOP_WORDS_NORM = {normalize_text(w) for w in _STOP_WORDS}


def tokenize(text: str) -> list[str]:
    norm = normalize_text(text)
    parts = [p for p in _NON_WORD.split(norm) if len(p) >= 2 and p not in _STOP_WORDS_NORM]
    expanded: list[str] = []
    for p in parts:
        expanded.append(p)
        # strip 'ال' / 'وال' / 'بال' / 'لل' for better stem overlap
        for pre in ("وال", "بال", "كال", "فال", "ال", "لل"):
            if p.startswith(pre) and len(p) - len(pre) >= 3:
                expanded.append(p[len(pre):])
                break
    return expanded


# ---------------------------------------------------------------------------
# Ingestion
# ---------------------------------------------------------------------------
def extract_text_from_file(raw: bytes, filename: str, mime_type: str) -> str:
    """Extract readable UTF-8 text from TXT, MD, DOCX, or PDF bytes."""
    low_name = filename.lower()
    if low_name.endswith(".docx") or "wordprocessingml" in mime_type:
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                xml_bytes = zf.read("word/document.xml")
            root = ET.fromstring(xml_bytes)
            paragraphs = []
            for p in root.iter():
                if p.tag.endswith("}p"):
                    texts = [node.text for node in p.iter() if node.tag.endswith("}t") and node.text]
                    if texts:
                        paragraphs.append("".join(texts))
            return "\n".join(paragraphs).strip()
        except Exception:
            pass

    if low_name.endswith(".pdf") or mime_type == "application/pdf":
        try:
            pypdf_mod = importlib.import_module("pypdf")
            reader = pypdf_mod.PdfReader(io.BytesIO(raw))
            pages = [page.extract_text() or "" for page in reader.pages]
            joined = "\n".join(pages).strip()
            if joined:
                return joined
        except Exception:
            pass
        # NOTE: Egyptian law PDFs are often scanned images -> need OCR; this fallback only catches text PDFs.
        decoded = raw.decode("utf-8", errors="ignore")
        if not re.search(r"[\u0600-\u06FFa-zA-Z]{4,}", decoded):
            decoded = raw.decode("latin-1", errors="ignore")
        chunks = re.findall(r"[\u0600-\u06FFa-zA-Z0-9\s\.\,\(\)\-\:]{8,}", decoded)
        return "\n".join(chunks).strip()

    for enc in ("utf-8-sig", "utf-8", "cp1256", "latin-1"):
        try:
            return raw.decode(enc).strip()
        except Exception:
            continue
    return ""


def chunk_bylaw_text(text: str, max_chars: int = 900, overlap: int = 120) -> list[dict[str, str]]:
    """Split legal text into article-aware chunks (one article = one chunk when possible)."""
    clean = re.sub(r"\r\n?", "\n", text).strip()
    if not clean:
        return []

    sections = [s.strip() for s in _ARTICLE_SPLIT.split(clean) if s and s.strip()]
    if len(sections) <= 1:
        sections = [p.strip() for p in re.split(r"\n\s*\n+", clean) if p.strip()]

    chunks: list[dict[str, str]] = []
    for sec in sections:
        m = _ARTICLE_MATCH.match(sec)
        art_ref = re.sub(r"\s+", " ", m.group(1)).strip().translate(_AR_DIGITS) if m else ""
        if len(sec) <= max_chars:
            chunks.append({"article_ref": art_ref, "content": sec})
            continue
        start = 0
        while start < len(sec):
            part = sec[start : start + max_chars].strip()
            if part:
                # keep the article heading on every piece so the model can cite it
                content = part if start == 0 or not art_ref else f"{art_ref} (تابع): {part}"
                chunks.append({"article_ref": art_ref, "content": content})
            start += max_chars - overlap
    return chunks


def ingest_legal_document(raw: bytes, filename: str, mime_type: str, source_id: str, doc_title: str = "") -> list[dict[str, Any]]:
    """Extract + chunk one legal document and tag every chunk with its legal source."""
    if source_id not in LEGAL_SOURCES:
        raise ValueError(f"Unknown source_id '{source_id}'. Use one of: {list(LEGAL_SOURCES)}")
    text = extract_text_from_file(raw, filename, mime_type)
    title = doc_title or LEGAL_SOURCES[source_id]["name_ar"]
    return [
        {**ch, "source_id": source_id, "doc_title": title, "filename": filename}
        for ch in chunk_bylaw_text(text)
    ]


# ---------------------------------------------------------------------------
# Who is the complaint against?
# ---------------------------------------------------------------------------
_SUBJECT_HINTS = {
    FACULTY: ("عضو هيئة التدريس", "عضو هيئه التدريس", "دكتور", "الدكتور", "استاذ", "أستاذ", "معيد", "مدرس مساعد", "professor", "lecturer", "faculty"),
    EMPLOYEE: ("موظف", "الموظف", "عامل", "العامل", "اداري", "إداري", "امن", "أمن", "employee", "staff"),
    STUDENT: ("طالب", "الطالب", "طالبة", "الطالبة", "طلاب", "student"),
}


def detect_subject_type(case: dict[str, Any]) -> str:
    """Return student / employee / faculty. Prefer the explicit field; fall back to keywords."""
    explicit = str(case.get("subject_type") or "").strip().lower()
    if explicit in (STUDENT, EMPLOYEE, FACULTY):
        return explicit
    text = normalize_text(f"{case.get('description', '')} {case.get('violation_type_ar', '')}")
    for kind in (FACULTY, EMPLOYEE, STUDENT):
        if any(normalize_text(h) in text for h in _SUBJECT_HINTS[kind]):
            return kind
    return STUDENT  # default; the committee should confirm


def sources_for(subject_type: str, case: dict[str, Any] | None = None) -> list[str]:
    ids = [sid for sid, s in LEGAL_SOURCES.items() if subject_type in s["audience"]]
    # Civil service law only if the employee is flagged as governed by it
    if "civil_service" in ids and not (case or {}).get("civil_service_employee"):
        ids.remove("civil_service")
    return ids


# ---------------------------------------------------------------------------
# Retrieval (BM25)
# ---------------------------------------------------------------------------
def retrieve_relevant_bylaws(
    query_text: str,
    bylaw_chunks: list[dict[str, Any]],
    regulations: list[dict[str, Any]],
    top_k: int = 6,
    allowed_sources: list[str] | None = None,
    max_per_source: int = 3,
) -> list[dict[str, Any]]:
    """Rank legal chunks + structured regulations with BM25, filtered by applicable sources."""
    q_set = set(tokenize(query_text))
    if not q_set:
        return []
    allowed = set(allowed_sources) if allowed_sources else set(LEGAL_SOURCES)

    corpus: list[dict[str, Any]] = []
    for ch in bylaw_chunks:
        sid = ch.get("source_id", "uni_bylaw")
        if sid not in allowed:
            continue
        corpus.append({
            "source": "law_doc",
            "source_id": sid,
            "law_name_ar": LEGAL_SOURCES[sid]["name_ar"],
            "doc_title": ch.get("doc_title", ""),
            "article_ref": ch.get("article_ref", ""),
            "content": ch["content"],
            "penalty_ar": "", "penalty_en": "", "repeat_penalty_ar": "", "repeat_penalty_en": "",
            "tokens": tokenize(ch.get("article_ref", "") + " " + ch["content"]),
        })
    if REGULATION_SOURCE_ID in allowed:
        for r in regulations:
            combined = " ".join(r.get(k, "") for k in ("type_ar", "type_en", "article_ar", "text_ar", "text_en", "penalty_ar", "repeat_penalty_ar"))
            corpus.append({
                "source": "regulation",
                "source_id": REGULATION_SOURCE_ID,
                "law_name_ar": LEGAL_SOURCES[REGULATION_SOURCE_ID]["name_ar"],
                "doc_title": r.get("type_ar", ""),
                "article_ref": r.get("article_ar", ""),
                "content": f"{r.get('type_ar', '')}: {r.get('text_ar', '')} | العقوبة: {r.get('penalty_ar', '')} | العود: {r.get('repeat_penalty_ar', '')}",
                "penalty_ar": r.get("penalty_ar", ""),
                "penalty_en": r.get("penalty_en", ""),
                "repeat_penalty_ar": r.get("repeat_penalty_ar", ""),
                "repeat_penalty_en": r.get("repeat_penalty_en", ""),
                "tokens": tokenize(combined),
            })
    if not corpus:
        return []

    N = len(corpus)
    df: dict[str, int] = {}
    for doc in corpus:
        for tok in set(doc["tokens"]):
            df[tok] = df.get(tok, 0) + 1
    avg_len = sum(len(d["tokens"]) for d in corpus) / max(1, N)
    k1, b = 1.4, 0.75

    scored: list[dict[str, Any]] = []
    for doc in corpus:
        toks = doc["tokens"]
        if not toks:
            continue
        tf: dict[str, int] = {}
        for tok in toks:
            tf[tok] = tf.get(tok, 0) + 1
        score, matched = 0.0, 0
        for qt in q_set:
            if qt not in tf:
                continue
            matched += 1
            idf = math.log(1.0 + (N - df[qt] + 0.5) / (df[qt] + 0.5))
            denom = tf[qt] + k1 * (1.0 - b + b * (len(toks) / max(1.0, avg_len)))
            score += idf * (tf[qt] * (k1 + 1.0)) / denom
        if score <= 0:
            continue
        score *= LEGAL_SOURCES[doc["source_id"]]["weight"]  # specific law beats general law
        if "مواد الإصدار" in doc["article_ref"]:
            score *= 0.5
        out = {k: v for k, v in doc.items() if k != "tokens"}
        out.update(score=round(score, 3), matched_terms=matched, level=LEGAL_SOURCES[doc["source_id"]]["level"])
        scored.append(out)

    scored.sort(key=lambda x: -x["score"])
    # diversity: don't let one law fill all slots
    picked: list[dict[str, Any]] = []
    per_src: dict[str, int] = {}
    for d in scored:
        if per_src.get(d["source_id"], 0) >= max_per_source:
            continue
        picked.append(d)
        per_src[d["source_id"]] = per_src.get(d["source_id"], 0) + 1
        if len(picked) >= top_k:
            break
    return picked


# ---------------------------------------------------------------------------
# LLM calls
# ---------------------------------------------------------------------------
def _extract_penalty_from_bylaw_text(text: str, is_repeat: bool) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    keywords = ("العود", "تكرار", "repeat") if is_repeat else (
        "العقوبة", "الجزاء", "يعاقب", "يجازى", "فصل", "إنذار", "انذار", "لفت نظر", "خصم", "إيقاف", "ايقاف", "حرمان", "إلغاء", "غرامة", "penalty")
    for ln in lines:
        if any(k in ln.lower() for k in keywords):
            return ln[:220]
    return ""


def _call_gemini_if_configured(prompt: str) -> dict[str, Any] | None:
    api_key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if not api_key:
        return None
    model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
    }
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
    except Exception:
        return None


def _call_openai_if_configured(prompt: str) -> dict[str, Any] | None:
    api_key = (os.environ.get("OPENAI_API_KEY") or "").strip()
    if not api_key:
        return None
    payload = {
        "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        "response_format": {"type": "json_object"},
        "temperature": 0.1,
        "messages": [
            {"role": "system", "content": "You are a university legal advisor AI. Respond strictly in JSON."},
            {"role": "user", "content": prompt},
        ],
    }
    try:
        req = urllib.request.Request("https://api.openai.com/v1/chat/completions",
                                     data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
                                     method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return json.loads(data["choices"][0]["message"]["content"])
    except Exception:
        return None


_SUBJECT_AR = {STUDENT: "طالب", EMPLOYEE: "موظف/عامل", FACULTY: "عضو هيئة تدريس"}

# الشكوى مكتوبة بالعامية والقانون بالفصحى: نضيف للبحث المصطلحات القانونية المقابلة لنوع المخالفة
LEGAL_TERMS = {
    "تغيب عن العمل": "غياب العامل الانقطاع عن العمل بدون عذر مواعيد العمل جزاء خصم",
    "إهمال وظيفي": "الإخلال بواجبات العمل أداء العمل بدقة وأمانة إهمال جزاء",
    "سرقة": "اختلاس أموال صاحب العمل الأمانة الخطأ الجسيم الفصل",
    "اعتداء بدني": "اعتداء على الزملاء صاحب العمل عنف جسدي الخطأ الجسيم",
    "إساءة لفظية": "عنف لفظي اعتداء إهانة الزملاء السلوك",
    "تحرش": "التحرش عنف جنسي سلوك مكان العمل",
    "تزوير": "تزوير تقديم شهادات أو مستندات مزورة انتحال الخطأ الجسيم",
    "إتلاف ممتلكات": "إتلاف مهمات آلات منتجات فقد صاحب العمل تعويض",
    "سوء استغلال السلطة": "استغلال الوظيفة الحصول على منفعة قبول هدايا رشوة إفشاء أسرار",
    "تدخين في الأماكن الممنوعة": "التدخين الأماكن المحظورة لائحة تنظيم العمل",
    "الإخلال بالنظام": "الإخلال بالنظام لائحة تنظيم العمل السلوك",
    "غش في الامتحان": "الامتحان الغش تأديب الطلاب",
}
_DISCIPLINE_TERMS = {
    STUDENT: "تأديب الطلاب اللائحة الداخلية للجامعة ضمانات التأديب حق الدفاع",
    FACULTY: "تأديب أعضاء هيئة التدريس المدرسين المساعدين المعيدين اللائحة الداخلية حق الدفاع",
    EMPLOYEE: "الجزاءات التأديبية مساءلة العامل تأديبيا",
}


def build_prompt(case: dict[str, Any], subject_type: str, prior_count: int, retrieved: list[dict[str, Any]]) -> str:
    context = "\n\n".join(
        f"[{i+1}] المصدر: {c['law_name_ar']} | {c['article_ref'] or c['doc_title']}\n{c['content']}"
        for i, c in enumerate(retrieved)
    ) or "(لم يتم استرجاع نصوص)"
    return (
        "بصفتك مستشاراً قانونياً بجامعة خاصة في مصر، اقترح قراراً مبدئياً في الشكوى التالية "
        "بالاعتماد على النصوص المسترجعة أدناه فقط، والقرار سيراجعه عضو بلجنة التحقيق.\n\n"
        "قواعد التطبيق:\n"
        "1) طبّق لائحة الجامعة الداخلية أولاً ما لم تخالف القانون، ثم قانون الجامعات الخاصة والأهلية، "
        "ثم القانون العام (قانون العمل أو الخدمة المدنية) فيما لم يرد فيه نص خاص.\n"
        "2) لا تذكر مادة أو عقوبة غير موجودة في النصوص المسترجعة. إن لم تكفِ النصوص فاجعل القرار \"استيفاء بيانات\" "
        "أو \"إحالة للتحقيق\" واذكر السبب.\n"
        "3) القرار المبدئي واحد من: " + " / ".join(DECISION_OPTIONS_AR) + ".\n"
        "4) لا توقع عقوبة دون تحقيق؛ اكتب العقوبة المتوقعة إن ثبتت المخالفة.\n\n"
        f"المشكو في حقه: {_SUBJECT_AR.get(subject_type, subject_type)}\n"
        f"نوع المخالفة: {case.get('violation_type_ar', '')}\n"
        f"الوصف: {case.get('description', '')}\n"
        f"المكان: {case.get('location', '')}\n"
        f"الأولوية: {case.get('priority', '')}\n"
        f"عدد السوابق غير المحفوظة: {prior_count}\n\n"
        f"النصوص المسترجعة:\n{context}\n\n"
        "أعد JSON بهذه الحقول فقط:\n"
        '{"decision_ar": "", "applicable_law_ar": "", "article_ar": "", "article_en": "", '
        '"penalty_ar": "", "penalty_en": "", "rationale_ar": "", "rationale_en": "", '
        '"cited_refs": [1], "missing_info_ar": "", "confidence": 0.0}'
    )


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------
def predict_penalty_with_rag(
    *,
    case: dict[str, Any],
    prior_count: int,
    bylaw_chunks: list[dict[str, Any]],
    regulations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Pick the applicable laws, retrieve their articles, and propose a preliminary decision."""
    is_repeat = prior_count >= 1
    subject_type = detect_subject_type(case)
    allowed = sources_for(subject_type, case)

    query = " ".join(str(case.get(k, "")) for k in ("violation_type_ar", "violation_type_en", "description", "location"))
    query += " " + LEGAL_TERMS.get(str(case.get("violation_type_ar", "")), "") + " " + _DISCIPLINE_TERMS.get(subject_type, "")
    retrieved = retrieve_relevant_bylaws(query, bylaw_chunks, regulations, top_k=8, allowed_sources=allowed, max_per_source=4)

    base = {"subject_type": subject_type, "applicable_sources": [LEGAL_SOURCES[s]["name_ar"] for s in allowed],
            "is_repeat": is_repeat, "citations": retrieved}

    prompt = build_prompt(case, subject_type, prior_count, retrieved)
    llm_res = _call_gemini_if_configured(prompt) or _call_openai_if_configured(prompt)
    if llm_res and (llm_res.get("decision_ar") or llm_res.get("penalty_ar")):
        try:
            conf = max(0.0, min(1.0, float(llm_res.get("confidence", 0.7))))
        except (TypeError, ValueError):
            conf = 0.7
        return {
            "engine": "llm_rag", **base,
            "decision_ar": str(llm_res.get("decision_ar", "إحالة للتحقيق")),
            "applicable_law_ar": str(llm_res.get("applicable_law_ar", "")),
            "article_ar": str(llm_res.get("article_ar", "")),
            "article_en": str(llm_res.get("article_en", "")),
            "penalty_ar": str(llm_res.get("penalty_ar", "")),
            "penalty_en": str(llm_res.get("penalty_en", "")),
            "rationale_ar": str(llm_res.get("rationale_ar", "")),
            "rationale_en": str(llm_res.get("rationale_en", "")),
            "missing_info_ar": str(llm_res.get("missing_info_ar", "")),
            "confidence": conf,
        }

    # ---- Deterministic offline fallback ----
    if not retrieved:
        vtype = str(case.get("violation_type_ar") or "")
        known = vtype and vtype != "غير محدد"
        high = str(case.get("priority", "")).lower() in ("high", "urgent", "عاجل", "عالية")
        return {
            "engine": "local_rag", **base,
            # مفيش نص مسترجع: نعتمد على التصنيف، والمادة تحددها اللجنة
            "decision_ar": ("إحالة عاجلة" if high else "إحالة للتحقيق") if known else "استيفاء بيانات",
            "applicable_law_ar": "", "article_ar": case.get("legal_article") or "", "article_en": "",
            "penalty_ar": "", "penalty_en": "",
            "rationale_ar": "لم يُعثر على نص مطابق في المصادر المطبقة؛ تحتاج الشكوى لاستيفاء بيانات أو مراجعة يدوية.",
            "rationale_en": "No matching provision found in the applicable sources; needs more information / manual review.",
            "missing_info_ar": "تفاصيل الواقعة ونوع المخالفة",
            "confidence": 0.4,
        }

    # most specific level first, then score
    top_score = retrieved[0]["score"]
    strong = [d for d in retrieved if d["score"] >= 0.75 * top_score]
    best = sorted(strong, key=lambda d: (d["level"], -d["score"]))[0]
    top_reg = next((r for r in retrieved if r["source"] == "regulation"), None)

    if best["source"] == "regulation":
        pen_ar = best["repeat_penalty_ar"] if is_repeat and best["repeat_penalty_ar"] else best["penalty_ar"]
        pen_en = best["repeat_penalty_en"] if is_repeat and best["repeat_penalty_en"] else best["penalty_en"]
    else:
        pen_ar, pen_en = "", ""
        if is_repeat:  # repeat-offense rule is often in a neighbouring article of the same law
            for d in (x for x in retrieved if x["source_id"] == best["source_id"]):
                pen_ar = _extract_penalty_from_bylaw_text(d["content"], True)
                if pen_ar:
                    if d["article_ref"]:
                        best = {**best, "article_ref": f"{best['article_ref']} + {d['article_ref']}" if best["article_ref"] else d["article_ref"]}
                    break
        pen_ar = pen_ar or _extract_penalty_from_bylaw_text(best["content"], False)
        if best["source_id"] != "uni_bylaw":
            # القوانين العامة مافيهاش جدول مخالفات: العقوبة بتتحدد من لائحة الجامعة / لائحة الجزاءات
            pen_ar, pen_en = "", ""
        if not pen_ar and top_reg:
            pen_ar = top_reg["repeat_penalty_ar"] if is_repeat else top_reg["penalty_ar"]
            pen_en = top_reg["repeat_penalty_en"] if is_repeat else top_reg["penalty_en"]

    priority = str(case.get("priority", "")).lower()
    decision = "إحالة عاجلة" if priority in ("high", "urgent", "عاجل", "عالية") else "إحالة للتحقيق"

    art = best["article_ref"] or best["doc_title"]
    repeat_ar = f" مع مراعاة العود لوجود ({prior_count}) سوابق." if is_repeat else ""
    repeat_en = f" Repeat offense ({prior_count} prior) considered." if is_repeat else ""
    conf = min(0.9, round(0.55 + min(0.25, best["score"] * 0.04) + (0.05 if best["level"] == 1 else 0.0), 2))

    return {
        "engine": "local_rag", **base,
        "decision_ar": decision,
        "applicable_law_ar": best["law_name_ar"],
        "article_ar": art, "article_en": art,
        "penalty_ar": pen_ar, "penalty_en": pen_en,
        "rationale_ar": f"أقرب نص في المصدر الأخص: {best['law_name_ar']} — {art} (من {len(retrieved)} نصوص مسترجعة).{repeat_ar}",
        "rationale_en": f"Closest provision in the most specific source: {LEGAL_SOURCES[best['source_id']]['name_en']} — {art} ({len(retrieved)} retrieved).{repeat_en}",
        "missing_info_ar": "",
        "confidence": conf,
    }
