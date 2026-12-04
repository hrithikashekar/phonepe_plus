"""PhonePe Pulse ETL: clones nothing, reads ./pulse/data and writes tidy CSVs."""
import json, os, re, glob
import pandas as pd
BASE="pulse/data"; OUT="data"
def meta(p):
    m=re.search(r"/(\d{4})/(\d)\.json$",p); y,q=int(m[1]),int(m[2])
    s=re.search(r"/state/([^/]+)/\d{4}/",p)
    return (s[1] if s else None),y,q
def dclean(n): return clean(re.sub(r"\s+district$","",n.strip(),flags=re.I))
def clean(n): return None if n is None else n.replace("-"," ").replace(" & "," and ").replace("&","and").title().replace(" And "," and ")
def L(p): return json.load(open(p))["data"]
rows={k:[] for k in "agg_txn agg_user map_txn map_user map_merchant top_txn top_user".split()}
for p in glob.glob(f"{BASE}/aggregated/transaction/country/india/**/*.json",recursive=True):
    s,y,q=meta(p)
    for t in L(p)["transactionData"]:
        for i in t["paymentInstruments"]:
            rows["agg_txn"].append(dict(State=clean(s) or "India (All)",Year=y,Quarter=q,TxnType=t["name"],TxnCount=i["count"]))
for p in glob.glob(f"{BASE}/aggregated/user/country/india/**/*.json",recursive=True):
    s,y,q=meta(p); rows["agg_user"].append(dict(State=clean(s) or "India (All)",Year=y,Quarter=q,RegisteredUsers=L(p)["aggregated"]["registeredCount"]))
for p in glob.glob(f"{BASE}/map/transaction/hover/country/india/**/*.json",recursive=True):
    s,y,q=meta(p)
    for h in L(p)["hoverDataList"]:
        m=h["metric"][0]; k="District" if s else "State"
        rows["map_txn"].append(dict(State=clean(s) if s else clean(h["name"]),District=dclean(h["name"]) if s else None,Year=y,Quarter=q,TxnCount=m["count"],TxnAmount=m["amount"]))
for p in glob.glob(f"{BASE}/map/user/hover/country/india/**/*.json",recursive=True):
    s,y,q=meta(p)
    for n,v in L(p)["hoverData"].items():
        rows["map_user"].append(dict(State=clean(s) if s else clean(n),District=dclean(n) if s else None,Year=y,Quarter=q,RegisteredUsers=v["registeredCount"]))
for p in glob.glob(f"{BASE}/map/merchant/hover/country/india/**/*.json",recursive=True):
    s,y,q=meta(p)
    for n,v in L(p)["hoverData"].items():
        rows["map_merchant"].append(dict(State=clean(s) if s else clean(n),District=dclean(n) if s else None,Year=y,Quarter=q,RegisteredMerchants=v["registeredCount"]))
for p in glob.glob(f"{BASE}/top/transaction/country/india/**/*.json",recursive=True):
    s,y,q=meta(p); d=L(p)
    for lvl in ("states","districts","pincodes"):
        for e in d.get(lvl) or []:
            rows["top_txn"].append(dict(ParentState=clean(s) or "India (All)",Level=lvl[:-1].title(),Entity=dclean(e["entityName"]),Year=y,Quarter=q,TxnCount=e["metric"]["count"]))
for p in glob.glob(f"{BASE}/top/user/country/india/**/*.json",recursive=True):
    s,y,q=meta(p); d=L(p)
    for lvl in ("states","districts","pincodes"):
        for e in d.get(lvl) or []:
            rows["top_user"].append(dict(ParentState=clean(s) or "India (All)",Level=lvl[:-1].title(),Entity=dclean(e["name"]),Year=y,Quarter=q,RegisteredUsers=e["registeredCount"]))
for k,v in rows.items():
    df=pd.DataFrame(v)
    if "Year" in df: df["Period"]=pd.to_datetime(df.Year.astype(str)+"-"+((df.Quarter-1)*3+1).astype(str)+"-01")
    df.to_csv(f"{OUT}/{k}.csv",index=False); print(k,df.shape)
