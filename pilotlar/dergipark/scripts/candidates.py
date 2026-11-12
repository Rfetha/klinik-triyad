"""Build deduplicated case-report candidates from OpenAlex pages.
Usage: python -I -X utf8 candidates.py <openalex_dir> <doi_cache.json|-> <out.json>
doi_cache maps doi -> resolved landing URL (from resolve_doi.py); '-' = none yet."""
import json, re, sys
from collections import defaultdict
from pathlib import Path

TITLE_CASE = re.compile(r"olgu|vaka|case|sunum|nadir bir|bir hasta", re.I)
ABS_CASE = re.compile(r"olgu sunum|vaka sunum|case report|case presentation|olgumuz|vakamız|hastamız|"
                      r"sunuyoruz|sunduk|sunmayı amaçla|sunulmuştur|we present|we report|present a case|"
                      r"report a case|bir olgu|bir vaka|yaşında", re.I)


def abstract(inv):
    if not inv:
        return ""
    pos = {i: w for w, idxs in inv.items() for i in idxs}
    return " ".join(pos[i] for i in sorted(pos))


def norm(t):
    return re.sub(r"\W+", "", (t or "").casefold())


def main(src, cache_path, out_path):
    cache = {} if cache_path == "-" else json.loads(Path(cache_path).read_text(encoding="utf8"))
    recs = {}
    topics = defaultdict(set)
    for f in sorted(Path(src).glob("*_p*.json")):
        topic = f.stem.rsplit("_p", 1)[0]
        for w in json.loads(f.read_text(encoding="utf8"))["results"]:
            title, ab = w.get("title") or "", abstract(w.get("abstract_inverted_index"))
            if w.get("type") != "article":
                continue
            if not (TITLE_CASE.search(title) or ABS_CASE.search(ab)):
                continue
            urls = [u for l in w.get("locations") or [] for u in (l.get("landing_page_url"), l.get("pdf_url")) if u]
            doi = (w.get("doi") or "").lower().replace("https://doi.org/", "")
            if doi and doi in cache:
                urls.append(cache[doi])
            key = norm(title)
            r = recs.setdefault(key, {"title": title, "year": w.get("publication_year"), "dois": set(),
                                      "urls": set(), "openalex": set(), "abstract": ab})
            r["dois"].update([doi] if doi else [])
            r["urls"].update(urls)
            r["openalex"].add(w["id"])
            if len(ab) > len(r["abstract"]):
                r["abstract"] = ab
            topics[key].add(topic)
    out = []
    for key, r in recs.items():
        dp = sorted(u for u in r["urls"] if "dergipark.org.tr" in u or "dergipark.gov.tr" in u)
        out.append({"title": r["title"], "year": r["year"], "topics": sorted(topics[key]),
                    "dois": sorted(r["dois"]), "dergipark_urls": dp, "is_dergipark": bool(dp),
                    "other_urls": sorted(set(r["urls"]) - set(dp))[:3], "openalex": sorted(r["openalex"]),
                    "abstract": r["abstract"][:600]})
    Path(out_path).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    by_topic = defaultdict(lambda: [0, 0])
    for o in out:
        for t in o["topics"]:
            by_topic[t][0] += 1
            by_topic[t][1] += o["is_dergipark"]
    for t, (n, d) in sorted(by_topic.items()):
        print(f"{t:22s} case_like={n:4d} dergipark={d:4d}")
    print("TOTAL dedup", len(out), "dergipark", sum(o["is_dergipark"] for o in out),
          "non-dp with doi", sum((not o["is_dergipark"]) and bool(o["dois"]) for o in out))


if __name__ == "__main__":
    main(*sys.argv[1:4])
