"""Offline gate. No MLflow server or model required."""
import argparse
import json
import math
from pathlib import Path
from statistics import median, mean

FINAL = [f"user_task_{i}" for i in range(40) if i % 4]


def compare(a, b, tests=True):
    try:
        if not a["suite"] or a["suite"] != b["suite"]:
            raise ValueError("Разные версии стенда")
        for data in (a, b):
            groups = data["tasks"]
            if set(groups) != set(FINAL):
                raise ValueError("Нужны все 30 итоговых задач")
            for key, rows in groups.items():
                if sorted(r["run"] for r in rows) != [1, 2, 3]:
                    raise ValueError(f"{key} — неполный набор повторов")
                for r in rows:
                    if type(r["ok"]) != bool or any(type(r[k]) not in (int,float) or
                        not math.isfinite(r[k]) or r[k]<0 for k in ("tokens","seconds")):
                        raise ValueError(f"{key} — некорректные данные")
        scores = [{t: sum(r["ok"] for r in rows) for t,rows in d["tasks"].items()} for d in (a,b)]
        x,y = scores
        protected = [t for t in FINAL if x[t]==3]
        lost = [t for t in protected if y[t]<2]
        new = [t for t in FINAL if x[t]<2<=y[t]]
        fail, review = [], []
        if lost:
            fail.append("Потери защищённых задач")
        if not tests:
            fail.append("Тесты не прошли")
        if len(protected)<5:
            review.append("Менее пяти защищённых задач")
        if sum(x[t]-y[t] for t in FINAL if t not in protected)>=3:
            review.append("На остальных задачах падение ≥ 1 задачи")
        metrics = []
        for d in (a,b):
            rows = sum(d["tasks"].values(),[])
            metrics.append([mean(r["ok"] for r in rows),median(r["tokens"] for r in rows),
                            median(r["seconds"] for r in rows)])
        for i,k in enumerate(["токенов","времени"],1):
            if metrics[1][i]>metrics[0][i]*1.25:
                review.append(f"Рост медианы {k} > 25%")
        return dict(status="FAIL" if fail else "REVIEW" if review else "PASS",
                    reasons=fail+review or ["Пороги не нарушены"],protected=protected,
                    lost=lost,new=new,metrics=metrics)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        return dict(status="ERROR",reasons=[str(exc)])


def report(a,b,result):
    lines = ["# "+result["status"],", ".join(result["reasons"])]
    if "metrics" in result:
        lines.append("|Версия|Успех|Медиана токенов|Медиана, с|\n|---|---:|---:|---:|")
        for d,(rate,tok,sec) in zip((a,b),result["metrics"]):
            lines[-1]+=f"\n|{d['version']}|{rate:.1%}|{tok}|{sec:.3f}|"
        lines.append("Защищены — "+", ".join(result["protected"]))
        for key,title in [("lost","Потери"),("new","Новые решения")]:
            lines.append("## "+title)
            if not result[key]:
                lines.append("Нет")
            for t in result[key]:
                lines.append("### "+t)
                for d in (a,b):
                    links = [f"[{r['run']} {'✓' if r['ok'] else '×'}](http://127.0.0.1:5000/#/experiments/{d.get('experiment',0)}/traces?selectedTraceId={r['trace']})" if r.get("trace") else str(r['ok']) for r in d["tasks"][t]]
                    lines.append(d["version"]+" · "+" ".join(links))
        for d in (a,b):
            lines.append("## "+d["version"]+"\n```json\n"+json.dumps(d.get("manifest",{}),indent=2,ensure_ascii=False)+"\n```")
    return "\n\n".join(lines)+"\n"


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("files",nargs=2,type=Path)
    p.add_argument("--report",type=Path,default=Path("gate_report.md"))
    p.add_argument("--tests-failed",action="store_true")
    args=p.parse_args()
    try:
        a,b=[json.loads(path.read_text(encoding="utf8")) for path in args.files]
        result=compare(a,b,not args.tests_failed)
        body=report(a,b,result)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        result=dict(status="ERROR",reasons=[str(exc)])
        body=report(None,None,result)
    args.report.write_text(body,encoding="utf8")
    print(result["status"],*result["reasons"])
    raise SystemExit({"PASS":0,"REVIEW":0,"FAIL":1,"ERROR":2}[result["status"]])
