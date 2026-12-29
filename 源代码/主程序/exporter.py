"""JSON 备份与完全离线的 HTML 报告导出。"""

import html
import json
from pathlib import Path
from typing import Any, Dict, List

from storage import SCHEMA_VERSION, validate_entries
from stats import heatmap, summarize


def export_json(entries: List[Dict[str, Any]], path: Path) -> None:
    clean = validate_entries(entries)
    payload = {"app": "douya-freq-log", "schema_version": SCHEMA_VERSION, "entries": clean}
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def export_html(entries: List[Dict[str, Any]], path: Path) -> None:
    clean = validate_entries(entries)
    summary = summarize(clean)
    chart = heatmap(clean)
    embedded = json.dumps({"entries": clean, "summary": summary, "heatmap": chart}, ensure_ascii=False)
    embedded = embedded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    title = "豆芽守听日志报告"
    document = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root{{color-scheme:light;--ink:#17243a;--muted:#607089;--paper:#f5f8fc;--line:#dce5ef;--blue:#2459d3;--mint:#19a88a}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 "Microsoft YaHei",sans-serif}}
main{{max-width:1120px;margin:36px auto;padding:0 22px}}header{{padding:30px;border-radius:22px;background:linear-gradient(125deg,#153f9d,#347be8 60%,#39bca0);color:white}}
h1{{margin:0 0 5px;font-size:30px}}header p{{margin:0;opacity:.88}}section{{margin-top:22px;padding:22px;border:1px solid var(--line);border-radius:18px;background:white}}
h2{{margin:0 0 16px;font-size:19px}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}
.card{{padding:16px;border-radius:14px;background:#f1f6ff}}.label{{color:var(--muted);font-size:13px}}.value{{margin-top:4px;font-size:23px;font-weight:700}}
.table-wrap{{overflow:auto}}table{{width:100%;border-collapse:collapse;white-space:nowrap}}th,td{{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left}}th{{color:var(--muted);font-size:13px}}
canvas{{width:100%;height:330px;display:block}}.empty{{padding:30px;color:var(--muted);text-align:center}}
@media(max-width:600px){{main{{margin:16px auto;padding:0 12px}}header,section{{padding:18px}}h1{{font-size:24px}}}}
</style>
</head>
<body><main>
<header><h1>📻 豆芽守听日志</h1><p>离线生成 · {count} 条守听记录</p></header>
<section><h2>守听概览</h2><div class="cards">
<div class="card"><div class="label">总日志数</div><div class="value" id="total">—</div></div>
<div class="card"><div class="label">最活跃频率</div><div class="value" id="active">—</div></div>
</div></section>
<section><h2>信号强度热图</h2><canvas id="heatmap" aria-label="按频率和日期展示的信号强度热图"></canvas></section>
<section><h2>守听记录</h2><div class="table-wrap"><table><thead><tr>
<th>日期时间</th><th>频率 (MHz)</th><th>模式</th><th>信号</th><th>呼号/台站</th><th>位置</th><th>备注</th>
</tr></thead><tbody id="rows"></tbody></table></div></section>
</main>
<script>
const report = {data};
document.getElementById("total").textContent = report.summary.total_logs;
document.getElementById("active").textContent = report.summary.most_active_frequency
  ? report.summary.most_active_frequency + " MHz" : "暂无数据";
const body = document.getElementById("rows");
if (!report.entries.length) body.innerHTML = '<tr><td class="empty" colspan="7">还没有守听记录</td></tr>';
for (const item of report.entries) {{
  const row = document.createElement("tr");
  for (const value of [item.timestamp.replace("T", " "), Number(item.frequency_mhz).toFixed(3),
    item.mode, "★".repeat(item.signal_strength) + "☆".repeat(5-item.signal_strength),
    item.callsign, item.location, item.notes]) {{
    const cell = document.createElement("td"); cell.textContent = value; row.appendChild(cell);
  }}
  body.appendChild(row);
}}
const canvas = document.getElementById("heatmap"), ctx = canvas.getContext("2d");
function paint() {{
  const ratio = window.devicePixelRatio || 1, width = canvas.clientWidth || 700, height = 330;
  canvas.width = width * ratio; canvas.height = height * ratio; ctx.setTransform(ratio,0,0,ratio,0,0);
  ctx.clearRect(0,0,width,height);
  const {{frequencies,days,cells}} = report.heatmap;
  if (!frequencies.length || !days.length) {{ctx.fillStyle="#607089";ctx.fillText("有更多日期与频率记录后，热图会显示在这里。",18,38);return;}}
  const left=100, top=30, cellW=Math.max(24,(width-left-12)/days.length), cellH=Math.min(34,(height-top-20)/frequencies.length);
  ctx.font="11px sans-serif"; ctx.fillStyle="#52627a"; ctx.textAlign="right";
  frequencies.forEach((frequency,r)=>{{ctx.fillText(frequency+" MHz",left-10,top+r*cellH+cellH*.65);
    days.forEach((day,c)=>{{const value=cells[frequency+"|"+day]||0;const x=left+c*cellW,y=top+r*cellH;
      ctx.fillStyle=value?`rgba(36,89,211,${{0.12+value*0.16}})`:"#edf1f6";ctx.fillRect(x+2,y+2,cellW-4,cellH-4);
      if(cellW>42&&r===0){{ctx.fillStyle="#607089";ctx.textAlign="center";ctx.fillText(day.slice(5),x+cellW/2,top-8);}}
    }});
  }});
}}
window.addEventListener("resize",paint);paint();
</script></body></html>""".format(title=html.escape(title), count=len(clean), data=embedded)
    Path(path).write_text(document, encoding="utf-8")
