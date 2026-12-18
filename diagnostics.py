"""Recompute paired timing and inspect tool output changes in MLflow."""
from pathlib import Path
import json
import sqlite3
from statistics import median
from series import comparisons
from gate import FINAL, compare


def read(v):
    return json.loads(Path("eval", v, "summary.json").read_text(encoding="utf8"))


def dev():
    a,b=[read(v)["tasks"] for v in ("off","on")]
    lines=["# Проверка влияния прогрева",
           "|Задача|Успех off / on|Токены off / on|Секунды off / on|",
           "|---|---|---:|---:|"]
    for t in a:
        x,y=a[t][0],b[t][0]
        lines.append(f"|{t}|{int(x['ok'])} / {int(y['ok'])}|{x['tokens']} / {y['tokens']}|{x['seconds']:.3f} / {y['seconds']:.3f}|")
    for n in (0,1):
        keys=list(a)[n:]
        off,on=[median(d[t][0]['seconds'] for t in keys) for d in (a,b)]
        paired=median(b[t][0]["seconds"]-a[t][0]["seconds"] for t in keys)
        lines.append(f"\n{len(keys)} пар. Медианы off / on — {off:.3f} / {on:.3f} с ({on/off-1:+.1%}). Медиана парных разностей — {paired:+.3f} с.")
    return "\n".join(lines)


def tools(db,trace):
    query="SELECT name,content FROM spans WHERE trace_id=? AND type='TOOL' ORDER BY start_time_unix_nano"
    for name,payload in db.execute(query,(trace,)):
        data=json.loads(json.loads(payload)["attributes"]["mlflow.spanOutputs"])
        yield name,data


def details(db):
    a=read("base")
    b=read("candidate")
    repairs=[read(v) for v in comparisons()[2:]]
    lost=compare(a,b)["lost"]
    titles="|".join(v["version"] for v in repairs)
    lines=["# Результаты по задачам",
           f"|Задача|base|aa|candidate|{titles}|Первый длинный ответ базы, символы|",
           "|---|"+"---:|"*(3+len(repairs))+"---|"]
    aa=read("aa")
    for t in FINAL:
        counts=[sum(r["ok"] for r in v["tasks"][t]) for v in (a,aa,b,*repairs)]
        item=next((f"{name} · {data['chars']}" for name,data in tools(db,a["tasks"][t][0]["trace"]) if data["chars"]>2000),"—")
        lines.append(f"|{t}|"+'|'.join(map(str,counts))+f"|{item}|")
    lines.append("\nУспехи из трёх повторов. Для длины взят первый повтор.\n")
    for t in lost:
        lines.append(f"## {t}\n")
        for v in (a,b,*repairs):
            r=v["tasks"][t][0]
            calls=[f"{name} ({s['chars']} → {s['visible_chars']})" for name,s in tools(db,r["trace"])]
            lines.append(f"- {v['version']} · {r['reason']} · {r['tokens']} токенов · " + " → ".join(calls))
        lines.append("")
    return "\n".join(lines)


if __name__=="__main__":
    with sqlite3.connect("file:mlflow.db?mode=ro",uri=True) as db:
        Path("DIAGNOSTICS.md").write_text(dev()+"\n\n"+details(db),encoding="utf8")
