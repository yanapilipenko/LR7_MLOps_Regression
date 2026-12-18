"""Reconstruct the first observable difference from stored spans."""
from itertools import zip_longest
from pathlib import Path
from statistics import mean
import json
import mlflow
from study import read
from gate import FINAL,compare


def steps(row):
    trace=mlflow.get_trace(row["trace"])
    for s in trace.data.spans[1:]:
        data=s.outputs or {}
        if s.span_type=="TOOL":
            yield s.name,data.get("result","")
        elif isinstance(data,dict):
            calls=[c["function"] for c in data.get("tool_calls") or []]
            yield "chat",json.dumps(calls or data.get("content"),ensure_ascii=False,sort_keys=True)
        else:
            yield "chat",str(data)


def diff(a,b):
    for i,(left,right) in enumerate(zip_longest(steps(a),steps(b)),1):
        if left==right:
            continue
        if not left or not right:
            return f"Шаг {i}. Одна траектория завершилась раньше."
        name,x=left
        other,y=right
        pos=next((k for k,(u,v) in enumerate(zip(x,y)) if u!=v),min(len(x),len(y)))
        detail=("Наблюдение обрезано до 2000 символов." if name!="chat" and len(y)==2000 and x.startswith(y)
                else "Изменился ответ модели." if name=="chat" else "Изменилось наблюдение.")
        return (f"Шаг {i}, {name} → {other}. {detail} Длины {len(x)} и {len(y)}. "
                f"Первое отличие на позиции {pos+1}.\n\n```text\n"
                f"База      {x[max(0,pos-35):pos+85]!r}\nСравнение {y[max(0,pos-35):pos+85]!r}\n```")
    return "Ответы и наблюдения совпали. Проверьте стоимость сериализации контекста."


def analyze():
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    base=read("base")
    lines=["# ЛР7. Как обнаружить регрессию ReAct",Path("forecast.md").read_text(encoding="utf8"),
           Path("eval/tracing.md").read_text(encoding="utf8")]
    for v in ("aa","candidate",Path("eval/latest.txt").read_text().strip()):
        d=read(v)
        r=compare(base,d)
        lines.extend([f"## {v} — {r['status']}",", ".join(r["reasons"])])
        for name,(rate,tok,sec) in zip(("base",v),r["metrics"]):
            lines.append(f"{name} · успех {rate:.1%}, медианы {tok} токенов и {sec:.2f} с.")
        x,y=base["tasks"],d["tasks"]
        strict=[t for t in r["protected"] if not all(row["ok"] for row in y[t])]
        lines.append(f"Защищено {len(r['protected'])} из 30. Потери по большинству — {len(r['lost'])}, при любом сбое — {len(strict)}.")
        def cost(t):
            return mean(row["tokens"] for row in y[t])-mean(row["tokens"] for row in x[t])
        for t in r["lost"] or [max(FINAL,key=cost)]:
            j=next((i for i,row in enumerate(y[t]) if not row["ok"]),0) if r["lost"] else 0
            a,b=x[t][j],y[t][j]
            lines.extend([f"### {t} · повтор {j+1} · среднее изменение {cost(t):+.1f} токена",
                          f"Трейсы `{a['trace']}` и `{b['trace']}`",diff(a,b)])
    lines.extend(["## Ограничения","Одна A/A-пара не оценивает вероятность ложной тревоги с высокой точностью. Три повтора при температуре 0 могут быть зависимыми. Порог 25% чувствителен к прогреву и конкуренции за CPU. Сравнение времени требует одинаковой машины.",
                  "## Кодогенерация","Codex адаптировал агент ЛР4, написал инструментацию, гейт, автоматические проверки и сводку. Числа извлечены из summary.json, фрагменты ответов — из MLflow. Различие спанов само по себе не доказывает причину ошибки."])
    Path("eval/analysis.md").write_text("\n\n".join(lines),encoding="utf8")


if __name__=="__main__":
    analyze()
