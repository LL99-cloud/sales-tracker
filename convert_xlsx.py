# 從業績總表 Excel 產生 data.js（含產品系列明細）
# 用法：python convert_xlsx.py "G:\My Drive\業績\2026\新業代業績總表(含target)_20260528 (忠季).xlsx"
import sys, json, re, os, datetime
import pandas as pd

path = sys.argv[1]
DIVS = ["Div1", "Div2", "Div3"]

# 年度與資料截止日：自動從檔名的 8 位數日期抓取（例：..._20260528... → 2026 / 2026-05-28）
_m = re.findall(r"(20\d{6})", os.path.basename(path))
if _m:
    _d = _m[-1]
    YEAR = _d[0:4]
    UPDATED = f"{_d[0:4]}-{_d[4:6]}-{_d[6:8]}"
else:
    YEAR = str(datetime.date.today().year)
    UPDATED = datetime.date.today().isoformat()

df = pd.read_excel(path, sheet_name="業績 DATA", dtype={"年": str, "月": str})
d = df[(df["年"] == YEAR) & (df["處別"].isin(DIVS))].copy()
d["業績金額"] = pd.to_numeric(d["業績金額"], errors="coerce")
d["目標金額"] = pd.to_numeric(d["目標金額"], errors="coerce")
d["月n"] = pd.to_numeric(d["月"], errors="coerce")

dup = d.groupby("業代名稱")["處別"].nunique()
assert (dup <= 1).all(), "有業代出現在多個處別: " + str(dup[dup > 1].index.tolist())

last_month = int(d[d["業績金額"].notna()]["月n"].max())

people = []
for (grp, name), sub in d.groupby(["處別", "業代名稱"]):
    products = []
    for series, ps in sub.groupby("產品系列"):
        target = int(round(ps["目標金額"].sum()))
        monthly = []
        for m in range(1, 13):
            if m <= last_month:
                monthly.append(int(round(ps.loc[ps["月n"] == m, "業績金額"].sum())))
            else:
                monthly.append(None)
        if target == 0 and not any(monthly[:last_month]):
            continue  # 該系列無目標也無業績，略過
        products.append({"series": series, "yearTarget": target, "monthly": monthly})
    products.sort(key=lambda x: -x["yearTarget"])
    people.append({"name": name, "group": grp, "products": products})

people.sort(key=lambda p: (p["group"], -sum(x["yearTarget"] for x in p["products"])))

def js_product(x):
    monthly = ", ".join("null" if v is None else str(v) for v in x["monthly"])
    return ('      { series: %s, yearTarget: %d, monthly: [%s] }'
            % (json.dumps(x["series"], ensure_ascii=False), x["yearTarget"], monthly))

def js_person(p):
    prods = ",\n".join(js_product(x) for x in p["products"])
    return ('    { name: %s, group: %s, products: [\n%s\n    ] }'
            % (json.dumps(p["name"], ensure_ascii=False),
               json.dumps(p["group"], ensure_ascii=False), prods))

header = """\
// ============================================================
// 業績資料檔 — 由 convert_xlsx.py 從業績總表 Excel 自動產生
// 重新產生：python convert_xlsx.py "<Excel檔路徑>"
// ============================================================
//
// 結構說明：
//   每位業代依「產品系列」拆分，每個系列有：
//     yearTarget : 該系列年度目標（元）＝ 1~12 月目標金額加總
//     monthly    : 該系列 1~12 月實際業績（元），尚無資料的月份為 null
//   範圍：處別 Div1/Div2/Div3（含空區），不含直營與經銷
//
"""

body = ",\n".join(js_person(p) for p in people)
js = (header
      + "const SALES_DATA = {\n"
      + f"  year: {YEAR},\n"
      + f'  updatedAt: "{UPDATED}",\n'
      + "  salespeople: [\n" + body + "\n  ]\n};\n")

with open("data.js", "w", encoding="utf-8") as f:
    f.write(js)

total_t = sum(x["yearTarget"] for p in people for x in p["products"])
total_a = sum(v for p in people for x in p["products"] for v in x["monthly"] if v)
series_all = sorted({x["series"] for p in people for x in p["products"]})
print(f"people={len(people)} series={len(series_all)} months=1-{last_month} "
      f"target={total_t:,} actual={total_a:,}")
