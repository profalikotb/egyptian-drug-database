#!/usr/bin/env python3
"""Generate review reports from a CC0 online source; never edit master data."""
import csv, io, json, re, urllib.request
from pathlib import Path
from collections import defaultdict

CSV_URL = "https://raw.githubusercontent.com/karem505/egyptian-drug-database/main/data/egyptian-drugs.csv"
README_URL = "https://raw.githubusercontent.com/karem505/egyptian-drug-database/main/README.md"
COLS = ["commercial_name_en","commercial_name_ar","scientific_name","manufacturer","drug_class","route","price_egp"]

def fetch(url):
    if url not in [CSV_URL, README_URL]:
        raise ValueError("Unapproved online source")
    req = urllib.request.Request(url, headers={"User-Agent":"profalikotb-drug-review/1.0"})
    with urllib.request.urlopen(req, timeout=60) as response:
        if response.geturl() != url:
            raise ValueError("Unexpected redirect")
        return response.read().decode("utf-8-sig")

def parse(text):
    reader = csv.DictReader(io.StringIO(text, newline=""))
    if reader.fieldnames != COLS:
        raise ValueError("Unexpected column schema: "+str(reader.fieldnames))
    result=[]
    for idx, row in enumerate(reader,2):
        if None in row or any(row[k] is None for k in COLS) or not row[COLS[0]].strip():
            raise ValueError("Invalid CSV row: "+str(idx))
        result.append({k:row[k].strip() for k in COLS})
    if len(result)<20000:
        raise ValueError("Unexpectedly small dataset: "+str(len(result)))
    return result

def norm(s):
    return re.sub(r"\s+"," ",s.strip().upper())

def key(row):
    return tuple(norm(row[k]) for k in ("commercial_name_en","scientific_name","manufacturer","route"))

def compare(master, online):
    local=defaultdict(list); remote=defaultdict(list)
    for r in master: local[key(r)].append(r)
    for r in online: remote[key(r)].append(r)
    added=[]; changed=[]; ambiguous=[]
    for k, candidates in sorted(remote.items()):
        existing=local.get(k,[])
        if len(candidates)!=1 or len(existing)>1:
            ambiguous.append([k[0],len(existing),len(candidates),"Ambiguous exact match"])
            continue
        row=candidates[0]
        if not existing:
            added.append(row)
            continue
        old=existing[0]["price_egp"]; new=row["price_egp"]
        if old==new: continue
        try:
            a=float(old); b=float(new)
        except ValueError:
            ambiguous.append([k[0],1,1,"Non-numeric price"])
            continue
        if a<=0 or b<=0:
            ambiguous.append([k[0],1,1,"Unknown price"])
        elif abs(a-b)>.005:
            changed.append([row["commercial_name_en"],row["scientific_name"],row["manufacturer"],row["route"],old,new,round((b-a)/a*100,1)])
    return added, changed, ambiguous

def save_csv(path, headings, rows):
    with open(path,"w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f);writer.writerow(headings)
        for row in rows:
            writer.writerow([row[h] for h in headings] if isinstance(row,dict) else row)

def main():
    license_text=fetch(README_URL)
    if not re.search(r"\bCC0\b|Creative Commons Zero",license_text,re.I):
        raise RuntimeError("CC0 permission is not confirmed; refusing data reuse")
    master=parse(Path("data/egyptian-drugs.csv").read_text(encoding="utf-8-sig"))
    online=parse(fetch(CSV_URL))
    added,changed,ambiguous=compare(master,online)
    out=Path("reports/latest");out.mkdir(parents=True,exist_ok=True)
    save_csv(out/"new_medicines_for_review.csv",COLS,added)
    save_csv(out/"price_changes_for_review.csv",["commercial_name_en","scientific_name","manufacturer","route","old_price_egp","candidate_price_egp","change_percent"],changed)
    save_csv(out/"ambiguous_matches_for_review.csv",["product","local_count","online_count","reason"],ambiguous)
    stats={"existing":len(master),"upstream":len(online),"new_candidates":len(added),"price_change_candidates":len(changed),"ambiguous":len(ambiguous),"source":CSV_URL,"license":"CC0 declared by upstream"}
    (out/"summary.json").write_text(json.dumps(stats,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"README.md").write_text(
        "# Weekly Egyptian medicine review\n\n"+
        f"- Existing master records: **{len(master):,}**\n"+
        f"- Upstream CC0 records: **{len(online):,}**\n"+
        f"- New candidates: **{len(added):,}**\n"+
        f"- Price-change candidates: **{len(changed):,}**\n"+
        f"- Ambiguous records: **{len(ambiguous):,}**\n\n"+
        "Source: "+CSV_URL+"\n\n"+
        "**For review only.** Master CSV and JSON are unchanged. Verify EDA registration, exact strength, formulation, pack, manufacturer and price. Products absent upstream must not be deleted. An online listing does not guarantee current regulatory status or price.\n",encoding="utf-8")
    print(json.dumps(stats))

if __name__=="__main__":
    main()
