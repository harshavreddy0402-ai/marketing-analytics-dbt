"""Execute the same model SQL locally using a limited ref() renderer."""
import csv, html, re, sqlite3
from pathlib import Path

ROOT=Path(__file__).parent
MODELS=["models/staging/stg_campaign_spend.sql","models/staging/stg_conversions.sql",
        "models/marts/fct_campaign_daily.sql","models/marts/mart_channel_performance.sql"]
def render(path):
    return re.sub(r"{{\s*ref\('([a-z_]+)'\)\s*}}",r"\1",path.read_text())
def load(conn):
    for table in ["campaign_spend","conversions"]:
        with open(ROOT/"seeds"/(table+".csv")) as f:
            rows=csv.DictReader(f); names=rows.fieldnames
            numeric={"impressions","clicks","spend_cents","revenue_cents"}
            conn.execute(f"CREATE TABLE {table} ("+",".join(n+(" INTEGER" if n in numeric else " TEXT") for n in names)+")")
            conn.executemany(f"INSERT INTO {table} VALUES ("+",".join("?" for _ in names)+")",([r[n] for n in names] for r in rows))
    for name in MODELS:
        path=ROOT/name; conn.execute(f"CREATE VIEW {path.stem} AS "+render(path))
    for file in sorted((ROOT/"tests").glob("*.sql")):
        if conn.execute(render(file)).fetchone(): raise ValueError(f"Failed data test: {file.name}")
    if conn.execute("SELECT conversion_id FROM stg_conversions GROUP BY conversion_id HAVING COUNT(*)>1 OR conversion_id IS NULL").fetchone():
        raise ValueError("Invalid conversion grain")
def results(conn):
    cur=conn.execute("SELECT * FROM mart_channel_performance ORDER BY channel")
    return [c[0] for c in cur.description],cur.fetchall()

def dashboard(rows,output):
    total_spend=sum(r[3] for r in rows)/100
    total_revenue=sum(r[5] for r in rows)/100
    total_conv=sum(r[4] for r in rows)
    max_rev=max(r[5] for r in rows)
    cards="".join(f"<article><small>{label}</small><strong>{value}</strong></article>" for label,value in [
        ("Ad spend",f"${total_spend:,.0f}"),("Attributed revenue",f"${total_revenue:,.0f}"),("Conversions",str(total_conv)),("ROAS",f"{total_revenue/total_spend:.2f}x")])
    trs=""
    for r in rows:
        name,imp,clicks,spend,conv,rev,ctr,cr,cpa,roas=r
        bar=f'<span class="bar" style="width:{rev/max_rev*100:.2f}%"></span>'
        cpa_text="—" if cpa is None else f"${cpa:,.2f}"
        trs+=f"<tr><th>{html.escape(name.title())}</th><td>{imp:,}</td><td>{ctr:.2%}</td><td>{conv}</td><td>${spend/100:,.0f}</td><td>${rev/100:,.0f}{bar}</td><td>{cpa_text}</td><td>{roas:.2f}x</td></tr>"
    output.write_text("""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Campaign performance</title><style>
    *{box-sizing:border-box}body{background:#eff3f2;margin:0;font-family:system-ui,sans-serif;color:#193c38}main{max-width:1100px;margin:auto;padding:44px 20px}h1{font-size:36px;margin-bottom:4px}p{color:#526663}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;margin:30px 0}article{background:#fff;border:1px solid #d9e3e0;padding:20px;border-radius:14px}small{display:block;color:#627773}strong{display:block;font-size:30px;margin-top:8px}table{width:100%;border-collapse:collapse;background:white;border-radius:12px;overflow:hidden}th,td{text-align:left;padding:16px;border-bottom:1px solid #e1e8e6}thead{background:#224f48;color:white}.bar{display:block;height:5px;background:#34a887;border-radius:4px;margin-top:7px}.wrap{overflow:auto}footer{margin-top:24px;font-size:13px;color:#526663}
    </style><main><h1>Campaign performance</h1><p>Dec 1–3, 2026 · Synthetic marketing data</p>"""+f"<section>{cards}</section>"+"""<h2>Channel results</h2><div class="wrap"><table><thead><tr><th>Channel</th><th>Impressions</th><th>CTR</th><th>Conversions</th><th>Spend</th><th>Revenue</th><th>CPA</th><th>ROAS</th></tr></thead><tbody>"""+trs+"</tbody></table></div><footer>Revenue is assigned to campaigns in the fixture; ROAS is a descriptive ratio, not causal lift. CPA is undefined for zero conversions.</footer></main></html>")
if __name__=="__main__":
    with sqlite3.connect(":memory:") as conn:
        load(conn)
        headers,rows=results(conn)
        with open(ROOT/"channel_report.csv","w",newline="") as f:
            w=csv.writer(f); w.writerow(headers); w.writerows(rows)
        dashboard(rows,ROOT/"dashboard.html")
        print("Wrote channel_report.csv and dashboard.html")
