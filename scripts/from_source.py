"""Fetch the texts, cut them into words, make the generated texts again, and compare the count tables with data/.
python3 scripts/from_source.py new_testament      39 New Testaments and their generated texts
python3 scripts/from_source.py voynich            the Voynich manuscript, 8 transliteration files
python3 scripts/from_source.py works              the 40 works used to find the formula (original texts only)
Needs the network, jieba 0.42.1, fugashi 1.5.2 and unidic-lite 1.0.8. No text is kept. A source file that has changed
since 2026-12 is reported."""
import hashlib
import multiprocessing as mp
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from spectrum_width import generate as G
from spectrum_width import tables as T
from spectrum_width import texts as X

count = {"same": 0, "different": 0}


def compare(name, words, table):
    ok = T.spectrum_of(G.counts_of(words)) == table["spectrum"]
    count["same" if ok else "different"] += 1
    if not ok:
        print("table differs:", name, flush=True)


def fetch(url, sha256=None):
    b = X.get(url)
    if sha256 and hashlib.sha256(b).hexdigest() != sha256:
        print("source file has changed:", url, flush=True)
    return b


def make(x):
    name, words, kind, table = x
    return name, G.generated_words(words, kind, table["seed_label"]), table


def new_testament():
    d = T.load("new_testament")
    get = lambda url: fetch(url, d["source_sha256"].get(url))
    vref = get(X.EBIBLE + "/metadata/vref.txt").decode("utf-8")
    dictionary = os.path.join(tempfile.mkdtemp(), "dict.txt.big")
    with open(dictionary, "wb") as f:
        f.write(get(X.JIEBA_BIG))
    verses = {}
    for b in d["books"]:
        if b["source"] == "eBible corpus":
            verses[b["id"]] = X.verses_ebible(get(f"{X.EBIBLE}/corpus/{b['file']}.txt").decode("utf-8"), vref)
        else:
            verses[b["id"]] = X.verses_corpus100(get(f"{X.CORPUS100}/{b['file']}.xml"))
    keys = X.shared_verses(verses.values())
    print("shared verses:", len(keys), "(stored:", d["shared_verses"], ")", flush=True)
    words = {b["id"]: X.new_testament_words(verses[b["id"]], keys, b["tokenizer"], dictionary) for b in d["books"]}
    jobs = []
    for b in d["books"]:
        w = words[b["id"]]
        compare(b["id"] + " original", w, b["tables"]["original"])
        jobs += [(f"{b['id']} {k}", w, k, t) for k, t in b["tables"].items() if k != "original"]
    with mp.Pool() as pool:
        for name, made, table in pool.imap_unordered(make, jobs):
            compare(name, made, table)


def voynich():
    d = T.load("voynich")
    words = X.words_ivtff(fetch(d["url"], d["sha256"]).decode("utf-8"))
    first = words[:X.L]
    merged = [X.merge_glyphs(w) for w in first]
    compare("original", first, d["tables"]["original"])
    jobs = [(k, merged if "merged" in k else first, k.split(",")[0], t) for k, t in d["tables"].items() if k != "original"]
    with mp.Pool() as pool:
        for name, made, table in pool.imap_unordered(make, jobs):
            compare(name, made, table)
    t = T.load("voynich_transliterations")
    alphabet = {(r["file"], r["alphabet"]) for r in t["rows"]}
    for name, alpha in sorted(alphabet):
        f = t["files"][name]
        w = X.words_ivtff(fetch(f["url"], f["sha256"]).decode("utf-8", "replace"), alpha)
        for r in t["rows"]:
            if (r["file"], r["alphabet"], r["kind"]) == (name, alpha, "original"):
                same = len(set(w[:r["words"]])) == r["V"]
                count["same" if same else "different"] += 1
                if not same:
                    print("number of word types differs:", name, alpha, r["words"], len(set(w[:r["words"]])), r["V"], flush=True)


def works():
    for w in T.load("forty_works")["works"]:
        try:
            if w["source"] == "Standard Ebooks":
                words = X.words_standard_ebooks(w["repository"], w["branch"])
            else:
                words = X.words_aozora(fetch(w["url"], w["zip_sha256"]))
        except Exception as e:
            print("could not be fetched:", w["id"], repr(e)[:150], flush=True)
            continue
        for n in (30000, 100000):
            if f"original, {n} words" in w["tables"]:
                compare(f"{w['id']} {n}", words[:n], w["tables"][f"original, {n} words"])


if __name__ == "__main__":
    for part in sys.argv[1:] or ["new_testament", "voynich"]:
        count.update(same=0, different=0)
        {"new_testament": new_testament, "voynich": voynich, "works": works}[part]()
        print(f"{part}: {count['same']} tables are the same, {count['different']} differ", flush=True)
