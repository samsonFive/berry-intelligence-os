"""Conservative, source-preserving presentation rules for company reports."""
from datetime import date
import re

EDITORIAL_STANDARD_VERSION = "company-report-editorial-v1"
EDITORIAL_RULES = (
    "Write fluent, concise American English, using program, catalog, color, center, labeled and fall. "
    "Use month-first visible dates such as November 13, 2025; retain month, year, season and range precision, "
    "and never invent an event day. Use MM/DD/YYYY only when a numeric date is necessary; never guess an ambiguous source date. "
    "Preserve quotations, original captions, legal and company names, source titles, URLs, variety names, identifiers and numbers exactly. "
    "Keep every material fact, date, source qualification and attribution of claims or allegations. "
    "State whose ownership or disclosed interest is being described and its as-of date. Prefer plain author prose such as "
    "rights holder and variety names; retain formal legal or registry terminology where its meaning matters. "
    "Include useful original captions with clearly labeled, natural American English translations, preserving names. "
    "Use readable spacing around labels, dates, identifiers and citations without changing internal identifier characters. "
    "Preserve real date ranges, for example May 25–26, 2022 and June–August 2026. "
    "Group comparable facts under short descriptive labels. Use one coherent, self-contained statement per item; "
    "use explicit JSON-escaped newlines for separate items. Semicolons are punctuation within a statement, never bullet instructions. "
    "Do not add literal bullet or list-marker characters; the report renderer supplies them. "
    "Keep subordinate clauses with their parent statement; do not create dangling lowercase fragments. "
    "Keep primary findings prominent and supplementary scope notes brief. Avoid repeated introductions, methods diaries, "
    "analysis and recommendations. Proofread grammar, punctuation, dates and bullet boundaries before returning the report."
)

_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
_MONTH = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)\.?"
_SEP = r"\s*(?:[-–—]|\bto\b)\s*"
_UK_WORDS = {
    "programme": "program", "programmes": "programs", "catalogue": "catalog", "catalogues": "catalogs",
    "colour": "color", "colours": "colors", "coloured": "colored", "colouring": "coloring",
    "centre": "center", "centres": "centers", "labelled": "labeled", "labelling": "labeling",
    "organisation": "organization", "organisations": "organizations", "organised": "organized",
    "recognised": "recognized", "recognises": "recognizes", "specialised": "specialized",
    "licence": "license", "licences": "licenses", "labour": "labor", "autumn": "fall",
}
_UK_PATTERN = re.compile(r"\b(?:" + "|".join(_UK_WORDS) + r")\b")


def _month(value):
    key = value.rstrip(".").lower()[:3]
    return next(index for index, name in enumerate(_MONTHS, 1) if name.lower().startswith(key))


def _valid(parts):
    try:
        date(parts[0], 1 if parts[1] is None else parts[1], 1 if parts[2] is None else parts[2])
        return parts
    except (ValueError, TypeError):
        return None


def _atom(value):
    """Parse only explicit, unambiguous year/month/day precision."""
    value = value.strip()
    match = re.fullmatch(r"(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?", value)
    if match:
        return _valid(tuple(int(part) if part else None for part in match.groups()))
    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value)
    if match:
        return _valid((int(match[3]), int(match[1]), int(match[2])))
    for pattern, order in (
        (rf"({_MONTH})\s+(\d{{1,2}}),?\s+(\d{{4}})", "mdy"),
        (rf"(\d{{1,2}})\s+({_MONTH})\s+(\d{{4}})", "dmy"),
        (rf"({_MONTH})\s+(\d{{4}})", "my"),
    ):
        match = re.fullmatch(pattern, value, re.I)
        if match:
            if order == "mdy":
                parts = (int(match[3]), _month(match[1]), int(match[2]))
            elif order == "dmy":
                parts = (int(match[3]), _month(match[2]), int(match[1]))
            else:
                parts = (int(match[2]), _month(match[1]), None)
            return _valid(parts)
    return None


def _display(parts):
    year, month, day = parts
    if day is not None:
        return f"{_MONTHS[month-1]} {day}, {year}"
    return f"{_MONTHS[month-1]} {year}" if month is not None else str(year)


def _range(first, last):
    if not first or not last or tuple(v or 1 for v in last) < tuple(v or 1 for v in first):
        return None
    if first[0] == last[0] and first[2] is not None and last[2] is not None:
        end = str(last[2]) if first[1] == last[1] else f"{_MONTHS[last[1]-1]} {last[2]}"
        text = f"{_MONTHS[first[1]-1]} {first[2]}–{end}, {first[0]}"
    elif first[0] == last[0] and first[1] is not None and last[1] is not None and first[2] is last[2] is None:
        text = f"{_MONTHS[first[1]-1]}–{_MONTHS[last[1]-1]} {first[0]}"
    else:
        text = _display(first) + "–" + _display(last)
    return first, text


def _label(value):
    single = _atom(value)
    if single:
        return single, _display(single)
    match = re.fullmatch(r"(spring|summer|autumn|fall|winter)\s+(\d{4})", value, re.I)
    if match and _valid((int(match[2]), None, None)):
        season = "Fall" if match[1].lower() == "autumn" else match[1].capitalize()
        return (int(match[2]), None, None), season + " " + match[2]
    match = re.fullmatch(r"(\d{4})\s+(onward|onwards)", value, re.I)
    if match and _valid((int(match[1]), None, None)):
        return (int(match[1]), None, None), match[1] + " onward"
    # Explicit endpoints, including ISO and cross-year ranges. Hyphens inside
    # an ISO atom do not succeed as a separator unless both sides are dates.
    for separator in re.finditer(_SEP, value, re.I):
        first, last = _atom(value[:separator.start()]), _atom(value[separator.end():])
        result = _range(first, last)
        if result:
            return result
    patterns = (
        (rf"({_MONTH})\s+(\d{{1,2}}){_SEP}(\d{{1,2}}),?\s+(\d{{4}})", "same-us"),
        (rf"(\d{{1,2}}){_SEP}(\d{{1,2}})\s+({_MONTH})\s+(\d{{4}})", "same-int"),
        (rf"({_MONTH})\s+(\d{{1,2}}){_SEP}({_MONTH})\s+(\d{{1,2}}),?\s+(\d{{4}})", "cross-us"),
        (rf"(\d{{1,2}})\s+({_MONTH}){_SEP}(\d{{1,2}})\s+({_MONTH})\s+(\d{{4}})", "cross-int"),
        (rf"({_MONTH}){_SEP}({_MONTH})\s+(\d{{4}})", "months"),
    )
    for pattern, kind in patterns:
        match = re.fullmatch(pattern, value, re.I)
        if not match:
            continue
        if kind == "same-us":
            first, last = (int(match[4]), _month(match[1]), int(match[2])), (int(match[4]), _month(match[1]), int(match[3]))
        elif kind == "same-int":
            first, last = (int(match[4]), _month(match[3]), int(match[1])), (int(match[4]), _month(match[3]), int(match[2]))
        elif kind == "cross-us":
            first, last = (int(match[5]), _month(match[1]), int(match[2])), (int(match[5]), _month(match[3]), int(match[4]))
        elif kind == "cross-int":
            first, last = (int(match[5]), _month(match[2]), int(match[1])), (int(match[5]), _month(match[4]), int(match[3]))
        else:
            first, last = (int(match[3]), _month(match[1]), None), (int(match[3]), _month(match[2]), None)
        return _range(_valid(first), _valid(last))
    return None


def canonical_timeline_date(label, sort_date):
    """Canonical U.S. label only when its explicit first bound matches sort precision."""
    if not isinstance(label, str) or not isinstance(sort_date, str) or len(label) > 200:
        return None
    if not re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", sort_date):
        return None
    expected = _atom(sort_date)
    parsed = _label(label.strip())
    return parsed[1] if expected and parsed and parsed[0] == expected else None


def literal_spans(text, *, brackets=True):
    """Quoted/bracketed spans, including unmatched openings, remain literal."""
    spans, stack, quote, start = [], [], None, None
    pairs = {"[": "]", "(": ")", "{": "}"}
    quotes = {'"': '"', "“": "”", "‘": "’", "«": "»", "'": "'"}
    backslashes = 0
    for index, character in enumerate(text):
        escaped = backslashes % 2 == 1
        backslashes = backslashes + 1 if character == "\\" else 0
        embedded_apostrophe = character in {"'", "’"} and index > 0 and index+1 < len(text) and text[index-1].isalnum() and text[index+1].isalnum()
        if quote:
            if character == quote and not escaped and not embedded_apostrophe:
                spans.append((start, index+1)); quote, start = None, None
            continue
        possessive = character == "'" and index > 0 and text[index-1].isalnum()
        if character in quotes and not escaped and not embedded_apostrophe and not possessive:
            quote, start = quotes[character], index
        elif brackets and character in pairs:
            stack.append((pairs[character], index))
        elif stack and character == stack[-1][0]:
            _, opening = stack.pop()
            spans.append((opening, index+1))
    if quote:
        spans.append((start, len(text)))
    spans.extend((opening, len(text)) for _, opening in stack)
    return spans


def _protected_spans(text, terms):
    spans = literal_spans(text, brackets=False)
    original_label = r"(?:original(?:[ -][A-Za-z]+){0,2}\s+(?:caption|excerpt|text)|source\s+(?:caption|excerpt)|(?:Spanish|French|Portuguese|Italian|German|Dutch|Turkish|Vietnamese|Chinese|Japanese|Korean|Indonesian|Polish|Russian|Arabic)(?:[ -](?:caption|excerpt|text))?)"
    for match in re.finditer(rf"\b{original_label}\s*:\s*", text, re.I):
        stop = text.find("\n", match.end())
        stop = len(text) if stop < 0 else stop
        translation = re.search(r"\bEnglish\s+translation\s*:", text[match.end():stop], re.I)
        if translation:
            stop = match.end() + translation.start()
        spans.append((match.start(), stop))
    spans.extend((m.start(), m.end()) for m in re.finditer(r"https?://[^\s<>]+", text))
    for term in terms:
        if isinstance(term, str) and term:
            pattern = (r"(?<!\w)" if term[0].isalnum() else "") + re.escape(term) + (r"(?!\w)" if term[-1].isalnum() else "")
            spans.extend((m.start(), m.end()) for m in re.finditer(pattern, text, re.I))
    # Source identifiers and business legal names are not house-style prose.
    identifier = r"\b(?=[\w./,\-]*\d)(?=[\w./,\-]*[A-Za-z_])\w+(?:[./,\-]\w+)*\b|\b\d[\d,]*(?:[/_.][\w,.-]+)+"
    spans.extend((m.start(), m.end()) for m in re.finditer(identifier, text))
    spans.extend((m.start(), m.end()) for m in re.finditer(r"\[(?:\d[\d/.,_\- ]*|[A-Za-z]+\d[\w./,\- ]*)\]", text))
    legal = r"\b[A-Z][\w’'&., -]{0,100}\b(?:Ltd\.?|Limited|LLC|Inc\.?|S\.?\s*de\s*R\.?L\.?\s*de\s*C\.?V\.?|S\.?A\.?\s*de\s*C\.?V\.?)"
    spans.extend((m.start(), m.end()) for m in re.finditer(legal, text))
    for match in re.finditer(r"\b\d{4}-\d{2}-\d{2}\b", text):
        if re.search(r"\b(?:application|certificate|case|registration|reference|identifier|file|title|record|number|id)\s*(?:number|no\.?|#|:)?\s*[\[(]?\s*$", text[max(0, match.start()-55):match.start()], re.I):
            spans.append((match.start(), match.end()))
    merged = []
    for begin, end in sorted(spans):
        if merged and begin <= merged[-1][1]:
            merged[-1] = merged[-1][0], max(end, merged[-1][1])
        else:
            merged.append((begin, end))
    return merged


_NAMED_DAY = rf"(?:{_MONTH}\s+\d{{1,2}},?\s+\d{{4}}|\d{{1,2}}\s+{_MONTH}\s+\d{{4}})"
_DATE_PHRASE = re.compile(
    rf"(?<![\w/-])(?:{_NAMED_DAY}{_SEP}{_NAMED_DAY}|"
    rf"{_MONTH}\s+\d{{1,2}}{_SEP}(?:{_MONTH}\s+)?\d{{1,2}},?\s+\d{{4}}|"
    rf"\d{{1,2}}(?:\s+{_MONTH})?{_SEP}\d{{1,2}}\s+{_MONTH}\s+\d{{4}}|"
    rf"{_MONTH}(?:\s+\d{{4}})?{_SEP}{_MONTH}\s+\d{{4}}|{_NAMED_DAY}|"
    rf"{_MONTH}\s+\d{{4}}|\d{{4}}-\d{{2}}-\d{{2}})(?![\w/-])", re.I
)


def _normalize_free(text):
    text = _DATE_PHRASE.sub(lambda m: (_label(m[0]) or (None, m[0]))[1], text)
    text = re.sub(r"\bAutumn(?=\s+\d{4}\b)", "Fall", text)
    return _UK_PATTERN.sub(lambda m: _UK_WORDS[m[0]], text)


def normalize_prose(text, protected_terms=()):
    """Normalize unambiguous author prose, never quotes, names, IDs or URLs.

    Lowercase vocabulary is deliberate: unrecognized proper names such as
    Centre-Val de Loire, Colour Centre and Autumn Crisp are left untouched.
    """
    if not isinstance(text, str) or not text:
        return text
    pieces, end = [], 0
    for begin, stop in _protected_spans(text, protected_terms):
        pieces.extend((_normalize_free(text[end:begin]), text[begin:stop])); end = stop
    pieces.append(_normalize_free(text[end:]))
    return "".join(pieces)


def card_parts(row):
    """Only explicit top-level newlines create card items; punctuation never does."""
    text = row["text"].strip()
    spans = literal_spans(text)
    outside = lambda index: not any(begin <= index < end for begin, end in spans)
    first_line_end = text.find("\n") if "\n" in text else len(text)
    colon = next((i for i, char in enumerate(text[:first_line_end]) if char == ":" and i+1 < len(text) and text[i+1].isspace() and outside(i)), None)
    label = text[:colon] if colon is not None and colon <= 70 else ""
    start = colon+1 if label else 0
    boundaries = [i for i in range(start, len(text)) if text[i] == "\n" and outside(i)]
    pieces, begin = [], start
    for stop in [*boundaries, len(text)]:
        value = text[begin:stop].strip()
        value = re.sub(r"^•\s+", "", value)
        if value:
            pieces.append(value)
        begin = stop+1
    return label, pieces or [text]
