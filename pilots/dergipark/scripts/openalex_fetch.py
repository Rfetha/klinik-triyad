"""Fetch Turkish-language OpenAlex works per topic; raw JSON pages -> out_dir/<topic>_pN.json.
Usage: python -I -X utf8 openalex_fetch.py <out_dir>"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

CASE = ("(olgu OR olgusu OR olguda OR olgunun OR vaka OR vakası OR vakada OR case OR sunum OR sunumu "
        "OR hasta OR hastada OR hastanın OR patient)")
TOPICS = {
    "metformin": "(metformin)",
    "gabapentin": "(gabapentin)",
    "pregabalin": "(pregabalin)",
    "nsaii": "(NSAİİ OR NSAII OR NSAID OR nonsteroid OR nonsteroidal OR diklofenak OR diclofenac OR ibuprofen "
             "OR naproksen OR naproxen OR ketoprofen OR deksketoprofen OR dexketoprofen OR meloksikam OR meloxicam "
             "OR indometazin OR indomethacin)",
    "digoksin": "(digoksin OR digoxin OR digitalis)",
    "dabigatran": "(dabigatran)",
    "rivaroksaban": "(rivaroksaban OR rivaroxaban)",
    "enoksaparin": "(enoksaparin OR enoxaparin)",
    "lityum": "(lityum OR lithium)",
    "kolsisin": "(kolşisin OR kolsisin OR colchicine)",
    "asiklovir": "(asiklovir OR acyclovir OR aciclovir OR valasiklovir OR valacyclovir)",
    "vankomisin": "(vankomisin OR vancomycin)",
    "aminoglikozit": "(aminoglikozit OR aminoglycoside OR gentamisin OR gentamicin OR amikasin OR amikacin "
                     "OR tobramisin OR tobramycin OR streptomisin)",
    "raas_hiperkalemi": "(spironolakton OR spironolactone OR enalapril OR ramipril OR lisinopril OR perindopril "
                        "OR kaptopril OR captopril OR \"ACE inhibitörü\") AND (hiperkalemi OR hiperpotasemi "
                        "OR hyperkalemia OR potasyum)",
    "allopurinol": "(allopurinol)",
    "genel_bby_toksisite": "(\"böbrek yetmezliği\" OR \"böbrek hasarı\" OR \"renal yetmezlik\" OR \"kronik böbrek\") "
                           "AND (toksisite OR toksisitesi OR intoksikasyon OR zehirlenme OR \"yan etki\" OR \"ilaç\")",
    "genis_kreatinin_ilac": "(kreatinin OR creatinine OR eGFR OR \"glomerüler filtrasyon\" OR \"kreatinin klirensi\") "
                            "AND (ilaç OR ilaca OR toksisite OR toksisitesi OR intoksikasyon OR zehirlenme OR \"yan etki\" "
                            "OR advers OR doz)",
}
SELECT = "id,doi,title,publication_year,type,language,locations,abstract_inverted_index"
MAX_PAGES = 3


def fetch(topic: str, q: str, out: Path) -> None:
    page, n_pages = 1, 1
    while page <= min(n_pages, MAX_PAGES):
        params = {"filter": f"title_and_abstract.search:{q} AND {CASE},language:tr",
                  "per-page": "200", "select": SELECT, "page": str(page)}
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
        with urllib.request.urlopen(url, timeout=60) as r:
            body = r.read()
        (out / f"{topic}_p{page}.json").write_bytes(body)
        meta = json.loads(body)["meta"]
        print(topic, page, meta.get("count"), meta.get("cost_usd"), flush=True)
        n_pages = -(-meta["count"] // 200)
        page += 1
        time.sleep(1.1)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    only = sys.argv[2:] or list(TOPICS)
    for t in only:
        fetch(t, TOPICS[t], out)
