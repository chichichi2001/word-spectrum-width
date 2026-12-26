"""Getting the texts and cutting them into words (Sections 3.1 and 3.2 of the paper).

Network and tokenizer packages (jieba 0.42.1, fugashi 1.5.2, unidic-lite 1.0.8) are used only inside the functions
that need them. The texts themselves are not part of this repository.
"""
import html
import io
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

L = 30_000                       # every text is compared at its first 30,000 words
EBIBLE = "https://raw.githubusercontent.com/BibleNLP/ebible/c531ff2da02843ded6d09afbe29a197ab844981f"
CORPUS100 = "https://raw.githubusercontent.com/christos-c/bible-corpus/44e5fca1bfb369a5da2ee23ebc6f421c88489c5c/bibles"
JIEBA_BIG = "https://raw.githubusercontent.com/fxsjy/jieba/master/extra_dict/dict.txt.big"
SE_RAW = "https://raw.githubusercontent.com/standardebooks/{repo}/{branch}/src/epub/{path}"
VOYNICH = "https://voynich.nu/data/{}.txt"
EGOV = "https://laws.e-gov.go.jp/api/1/lawdata/{}"
PIECE = 2_000
AGENT = {"User-Agent": "word-spectrum-width/1.0 (non-commercial word-frequency research)"}


def get(url, timeout=180):
    return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=timeout).read()


# ------------------------------------------------------------------ cutting into words
def words_common(text, turkish=False):
    """NFC and casefold; a word is a run of letters, marks and numbers; an apostrophe between two of them stays in the
    word; words made only of numbers are dropped. The invisible joiners U+200C and U+200D are removed, and U+A789, a
    letter in some alphabets although Unicode calls it a symbol, counts as a letter (both since 2026-12-27)."""
    is_word = lambda c: unicodedata.category(c)[0] in "LMN" or c == "\ua789"
    t = unicodedata.normalize("NFC", text.replace("\u200c", "").replace("\u200d", ""))
    if turkish:
        t = t.replace("İ", "i").replace("I", "ı")
    t = unicodedata.normalize("NFC", t.casefold())
    out, cur = [], []
    for i, c in enumerate(t):
        if is_word(c) or (c in "'’ʼ" and cur and i + 1 < len(t) and is_word(t[i + 1])):
            cur.append(c)
        elif cur:
            out.append("".join(cur))
            cur = []
    if cur:
        out.append("".join(cur))
    return [w for w in out if not all(unicodedata.category(c)[0] == "N" for c in w)]


_tools = {}


def words_japanese(text):
    """Morphemes (surface forms) of fugashi with unidic-lite, each passed through words_common."""
    if "ja" not in _tools:
        import fugashi
        _tools["ja"] = fugashi.Tagger()
    return [w for m in _tools["ja"](text) for w in words_common(m.surface)]


def words_chinese(text, dictionary):
    """jieba (exact mode, HMM on) with its large dictionary; white space removed first."""
    import jieba
    if "zh" not in _tools:
        jieba.set_dictionary(dictionary)
        jieba.initialize()
        _tools["zh"] = True
    return [w for s in jieba.cut(re.sub(r"\s+", "", text), cut_all=False, HMM=True) for w in words_common(s)]


# ------------------------------------------------------------------ New Testament
NT = ("MAT MRK LUK JHN ACT ROM 1CO 2CO GAL EPH PHP COL 1TH 2TH 1TI 2TI TIT PHM HEB JAS 1PE 2PE 1JN 2JN 3JN JUD "
      "REV").split()
CORPUS100_BOOKS = {"MAR": "MRK", "JOH": "JHN", "PHI": "PHP", "JAM": "JAS", "1JO": "1JN", "2JO": "2JN", "3JO": "3JN"}


def verses_ebible(text, vref):
    out = {}
    for ref, line in zip(vref.splitlines(), text.split("\n")):
        book, cv = ref.split()
        line = line.strip()
        if book in NT and line and line != "<range>":
            ch, v = cv.split(":")
            out[(book, int(ch), int(v))] = line
    return out


def verses_corpus100(xml_bytes):
    out = {}
    for s in ET.fromstring(xml_bytes).iter("seg"):
        p = s.get("id", "").split(".")
        if len(p) == 4 and s.text and s.text.strip():
            book = CORPUS100_BOOKS.get(p[1], p[1])
            if book in NT:
                out[(book, int(p[2]), int(p[3]))] = s.text.strip()
    return out


def shared_verses(books):
    """Verses that every book has, in canonical order."""
    return sorted(set.intersection(*map(set, books)), key=lambda k: (NT.index(k[0]), k[1], k[2]))


def without_note_marks(text):
    """Drop superscripts, subscripts and characters of category No (marks of footnotes stuck to words)."""
    def keep(c):
        name = unicodedata.name(c, "")
        return not (name.startswith(("SUPERSCRIPT", "SUBSCRIPT")) or unicodedata.category(c) == "No")
    return "".join(filter(keep, text))


def new_testament_words(verses, keys, tokenizer, dictionary=None):
    cut = {"common": words_common, "tr": lambda t: words_common(t, turkish=True), "ja": words_japanese,
           "zh": lambda t: words_chinese(t, dictionary)}[tokenizer]
    out = []
    for k in keys:
        out.extend(cut(without_note_marks(verses[k])))
        if len(out) >= L:
            break
    return out[:L]


# ------------------------------------------------------------------ Voynich manuscript (IVTFF transliteration files)
MERGED_GLYPHS = ("cth", "ckh", "cph", "cfh", "ch", "sh")
_PUA = 0xE000


def words_ivtff(text, alphabet="eva", comma_is_space=True, units=None):
    """Words of an IVTFF file in file order. '.' and ',' are spaces; '<!...>' is removed, any other '<...>' is a space;
    the first reading of '[a:b]' is taken; '@123;' is one rare glyph; words with '?' (unreadable) are dropped.
    alphabet: 'eva' keeps words of a-z and rare glyphs only, 'alnum' letters and digits, 'all' any symbol.
    units: only these unit types, e.g. {'P'} for paragraphs."""
    def ok(c):
        if _PUA <= ord(c) < _PUA + 6400:
            return True
        return {"eva": "a" <= c <= "z", "alnum": c.isalnum(), "all": c not in ".,<>[]{}@;"}[alphabet]
    out = []
    for line in text.splitlines():
        if not line.strip() or line.startswith("#") or re.match(r"^<([^>,.]+)>", line):
            continue                                        # comments and page headers
        m = re.match(r"^<([^>]+)>\s*(.*)$", line)
        if not m:
            continue
        unit = re.match(r"^[^,]+,.(\w)", m.group(1))
        if units is not None and (unit is None or unit.group(1) not in units):
            continue
        body = re.sub(r"<![^>]*>", "", m.group(2))
        body = re.sub(r"<[^>]*>", ".", body)
        body = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", body).replace("{", "").replace("}", "")
        body = re.sub(r"@(\d+);", lambda x: chr(_PUA + int(x.group(1)) % 6400), body)
        body = body.replace("!", "").replace("%", "").replace(",", "." if comma_is_space else "")
        out += [w for w in re.split(r"[.\s]+", body) if w and "?" not in w and all(map(ok, w))]
    return out


def merge_glyphs(word):
    """Eva letters cth, ckh, cph, cfh, ch, sh written as one character each."""
    for i, g in enumerate(MERGED_GLYPHS):
        word = word.replace(g, chr(0xF000 + i))
    return word


def words_codex_seraphinianus(text):
    """CS_OCR_TRANSLITERATION.txt: '#' lines mark places; '.' and white space are spaces; '?' is a rare glyph."""
    return " ".join(l for l in text.splitlines() if l.strip() and not l.startswith("#")).replace(".", " ").split()


# ------------------------------------------------------------------ the other works
def words_gutenberg(raw):
    lines = raw.decode("utf-8").splitlines()
    a = next(i for i, l in enumerate(lines) if l.startswith("*** START OF"))
    b = next(i for i, l in enumerate(lines) if l.startswith("*** END OF"))
    return words_common("\n".join(lines[a + 1:b]))


def words_law(xml_bytes):
    """e-Gov law XML: the sentences of the main provisions and of the original supplementary provisions."""
    def plain(el):                                          # text without ruby
        return (el.text or "") + "".join(("" if ch.tag == "Rt" else plain(ch)) + (ch.tail or "") for ch in el)

    def sentences(el):
        if el.tag == "Sentence":
            yield plain(el)
        elif el.tag != "TableStruct" and not el.tag.startswith("SupplProvisionAppdx"):
            for ch in el:
                yield from sentences(ch)
    body = next(ET.fromstring(xml_bytes).iter("LawBody"))
    return words_japanese("\n".join(s for part in body if part.tag == "MainProvision" or
                                    (part.tag == "SupplProvision" and "AmendLawNum" not in part.attrib)
                                    for s in sentences(part)))


SE_SKIP = set("titlepage imprint colophon uncopyright halftitlepage toc loi endnotes dedication epigraph glossary "
              "acknowledgments copyright".split())


def words_standard_ebooks(repo, branch="master"):
    opf = get(SE_RAW.format(repo=repo, branch=branch, path="content.opf")).decode("utf-8")
    href = dict(re.findall(r'<item[^>]*\bid="([^"]+)"[^>]*\bhref="([^"]+)"', opf))
    href.update({i: h for h, i in re.findall(r'<item[^>]*\bhref="([^"]+)"[^>]*\bid="([^"]+)"', opf)})
    parts = []
    for ref in re.findall(r'<itemref[^>]*\bidref="([^"]+)"', opf):
        f = href.get(ref, "")
        if not f.endswith(".xhtml") or f.rsplit("/", 1)[-1][:-6] in SE_SKIP:
            continue
        x = get(SE_RAW.format(repo=repo, branch=branch, path=f)).decode("utf-8")
        m = re.search(r"<body[^>]*>(.*)</body>", x, flags=re.S)
        body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", m.group(1) if m else x, flags=re.S)
        parts.append(html.unescape(re.sub(r"<[^>]+>", " ", body)))
    return words_common("\n".join(parts))


def words_aozora(zip_bytes):
    """Aozora Bunko zip: header, footer, ruby and annotations removed; fugashi surface forms, punctuation included."""
    z = zipfile.ZipFile(io.BytesIO(zip_bytes))
    lines = z.read(next(n for n in z.namelist() if n.lower().endswith(".txt"))).decode("cp932").splitlines()
    dash = [i for i, l in enumerate(lines) if re.fullmatch(r"-{10,}", l.strip())]
    end = next((i for i, l in enumerate(lines) if l.startswith("底本：")), len(lines))
    t = "\n".join(lines[dash[1] + 1 if len(dash) >= 2 else 0:end])
    t = re.sub(r"《[^》]*》", "", re.sub(r"※?［＃[^］]*］", "", t)).replace("｜", "")
    t = re.sub(r"\s+", "", t)
    if "ja" not in _tools:
        import fugashi
        _tools["ja"] = fugashi.Tagger()
    out, pieces, cur = [], [], ""                           # the tagger is given pieces of at most 2,000 characters
    for s in re.split(r"(?<=。)", t):
        while len(s) > PIECE:
            pieces += [cur, s[:PIECE]]
            cur, s = "", s[PIECE:]
        if len(cur) + len(s) > PIECE:
            pieces.append(cur)
            cur = ""
        cur += s
    for p in pieces + [cur]:
        out += [m.surface for m in _tools["ja"](p) if m.surface]
    return out
