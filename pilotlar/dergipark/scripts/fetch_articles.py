"""Fetch DergiPark landing page + PDF for each sampled article; extract license/lang/PDF text.
Usage: python -I -X utf8 fetch_articles.py <sample.json> <html_dir> <pdf_dir> <txt_dir> <meta_out.json>"""
import json, re, subprocess, sys, time
from pathlib import Path

import fitz

BASE = "https://dergipark.org.tr"


def landing(urls):
    for u in urls:
        m = re.search(r"dergipark\.(?:org|gov)\.tr/(?:(?:tr|en)/)?(?:pub/)?([^/]+)/(issue/\d+/\d+|article/\d+)", u)
        if m and "download" not in u:
            return f"{BASE}/tr/pub/{m.group(1)}/{m.group(2)}"
    return None


def curl(url, dest):
    r = subprocess.run(["curl", "--ssl-no-revoke", "-s", "-L", "--max-time", "60", "-o", str(dest),
                        "-w", "%{http_code} %{content_type}", url], capture_output=True, text=True)
    time.sleep(3)
    return r.stdout


def main(sample_p, html_d, pdf_d, txt_d, out_p, only=""):
    sample = json.loads(Path(sample_p).read_text(encoding="utf8"))
    keep = {int(x) for x in only.split(",") if x}
    old = {r["no"]: r for r in json.loads(Path(out_p).read_text(encoding="utf8"))} if keep else {}
    for d in (html_d, pdf_d, txt_d):
        Path(d).mkdir(parents=True, exist_ok=True)
    meta = []
    for i, s in enumerate(sample, 1):
        if keep and i not in keep:
            meta.append(old[i])
            continue
        rec = {"no": i, "title": s["title"], "topics": s["topics"], "dois": s["dois"]}
        url = landing(s["dergipark_urls"])
        rec["landing_url"] = url
        if url:
            h = Path(html_d) / f"{i:02d}.html"
            rec["html_status"] = curl(url, h)
            html = h.read_text(encoding="utf8", errors="replace")
            rec["citation_language"] = re.findall(r'citation_language" content="([^"]*)"', html)
            rec["license_links"] = sorted(set(re.findall(r"creativecommons\.org/licenses/([a-z\-]+/\d\.\d)", html)))
            pdf = re.search(r'citation_pdf_url" content="([^"]+)"', html)
            rec["pdf_url"] = (BASE + pdf.group(1)) if pdf and pdf.group(1).startswith("/") else (pdf.group(1) if pdf else None)
        else:
            dl = [u for u in s["dergipark_urls"] if "download/article-file" in u]
            rec["pdf_url"] = dl[0].replace("http://", "https://") if dl else None
        if rec.get("pdf_url"):
            p = Path(pdf_d) / f"{i:02d}.pdf"
            rec["pdf_status"] = curl(rec["pdf_url"], p)
            if p.read_bytes()[:5] == b"%PDF-":
                with fitz.open(p) as doc:
                    text = "\n".join(pg.get_text() for pg in doc)
                    rec["pdf_pages"] = doc.page_count
                (Path(txt_d) / f"{i:02d}.txt").write_text(text, encoding="utf8")
                rec["pdf_chars"] = len(text)
                rec["pdf_cc_mentions"] = sorted(set(re.findall(r"CC[ -]BY[\w\- ]{0,12}|Creative Commons[^\n]{0,60}", text)))[:4]
        print(i, rec.get("html_status"), rec.get("pdf_status"), rec.get("license_links"), rec.get("citation_language"),
              rec.get("pdf_chars"), "|", s["title"][:50], flush=True)
        meta.append(rec)
    Path(out_p).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    main(*sys.argv[1:7])
