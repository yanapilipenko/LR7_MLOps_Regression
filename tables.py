"""Generate report tables and plot from completed series only."""
import json
from pathlib import Path
from statistics import median
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gate import compare


def read(v,root="eval"):
    return json.loads(Path(root,v,"summary.json").read_text(encoding="utf8"))


def rows(d):
    return sum(d["tasks"].values(),[])


def table(series):
    output=["|Серия|Успехи|Успех|Медиана токенов|Медиана, с|Вызовы модели / инструментов|",
            "|---|---:|---:|---:|---:|---:|"]
    for d in series:
        r=rows(d)
        n=sum(x["ok"] for x in r)
        m=median(x["tokens"] for x in r)
        s=median(x["seconds"] for x in r)
        a,b=[sum(x[k] for x in r) for k in ("model_calls","tool_calls")]
        output.append(f"|{d['version']}|{n}/{len(r)}|{n/len(r):.1%}|{m:,.0f}|{s:.2f}|{a} / {b}|")
    return "\n".join(output)


def main():
    last=Path("eval/latest.txt").read_text().strip()
    base=read("base")
    others=[read(v) for v in ("aa","candidate",last)]
    lines=["# Сводные результаты", "## Отладка",table([read("off"),read("on")]),
           "## Итоговые серии",table([base]+others),
           "|Сравнение с base|Гейт|Защищено|Потери|Новые|Потери при строгом правиле|",
           "|---|---|---:|---:|---:|---:|"]
    for d in others:
        g=compare(base,d)
        strict=sum(not all(x["ok"] for x in d["tasks"][t]) for t in g["protected"])
        lines.append(f"|{d['version']}|{g['status']}|{len(g['protected'])}/30|{len(g['lost'])}|{len(g['new'])}|{strict}|")
    lines.extend(["## Остановки агента"])
    for d in [base]+others:
        counts=Counter(x["reason"] for x in rows(d))
        lines.append(f"- {d['version']} (90) — "+", ".join(f"{k} {v}" for k,v in counts.items()))
    lines.extend(["\n## Сценарный контроль",table([read(v,"control") for v in ("script","broken")]),
                  "Единицы токенов сценарного клиента условны."])
    Path("TABLES.md").write_text("\n\n".join(lines[:5])+"\n\n"+"\n".join(lines[5:]),encoding="utf8")
    keys=list(base["tasks"])
    fig,ax=plt.subplots(figsize=(12,2.5),layout="constrained")
    scores=[[sum(x["ok"] for x in d["tasks"][t]) for t in keys] for d in [base]+others]
    ax.imshow(scores,aspect="auto",cmap=matplotlib.colors.ListedColormap(["#fde2cf","#eea468","#68bab3","#12596a"]),vmin=0,vmax=3)
    for i,series in enumerate(scores):
        for j,s in enumerate(series):
            ax.text(j,i,str(s),ha="center",va="center",color="white" if s==3 else "#192b40")
    ax.set_xticks(range(len(keys)),[t.split("_")[-1] for t in keys])
    ax.set_yticks(range(4),[d["version"] for d in [base]+others])
    ax.set_title("Успешные повторы из трёх по номеру задачи",loc="left",pad=12)
    fig.savefig("outcomes.png",dpi=160)


if __name__=="__main__":
    main()
