"""Cross-check summaries against MLflow 3.18 SQLite spans, without inference."""
import json
import sqlite3
from pathlib import Path
from statistics import median


def audit(db,folder,versions):
    lines=["|Серия|Эпизоды|Вход|Выход|Ошибки TOOL|Время, с (мин / медиана / макс)|",
           "|---|---:|---:|---:|---:|---:|"]
    seen=set()
    for v in versions:
        d=json.loads(Path(folder,v,"summary.json").read_text(encoding="utf8"))
        times=[]
        inputs=outputs=errors=tools=0
        for t,rows in d["tasks"].items():
            for r in rows:
                times.append(r["seconds"])
                if v=="off":
                    assert r["trace"] is None
                    continue
                tid=r["trace"]
                assert tid and tid not in seen
                seen.add(tid)
                tags=dict(db.execute("SELECT key,value FROM trace_tags WHERE request_id=?",(tid,)))
                assert (tags["task"],tags["version"],tags["run"],tags["utility"])==(t,v,str(r["run"]),str(r["ok"]))
                spans=db.execute("SELECT type,span_id,parent_span_id,status,content FROM spans WHERE trace_id=? ORDER BY start_time_unix_nano",(tid,)).fetchall()
                # Revision 02c31e3 opened a model span before checking the limit.
                if len(spans)==2+r["tool_calls"]+r["model_calls"]:
                    limit=json.loads(spans[-1][-1])
                    assert r["reason"]=="max_tools" and spans[-1][0]=="CHAT_MODEL"
                    assert "Stopped at the tool-call limit" in limit["status"]["message"]
                    assert all(int(limit["attributes"]["gen_ai.usage."+key])==0 for key in ("input_tokens","output_tokens"))
                    spans.pop()
                assert spans[0][0]=="AGENT" and len(spans)==1+r["tool_calls"]+r["model_calls"]
                start=inputs+outputs
                for kind,_,parent,status,payload in spans[1:]:
                    assert parent==spans[0][1]
                    if kind=="CHAT_MODEL":
                        attrs=json.loads(payload)["attributes"]
                        inputs+=int(attrs["gen_ai.usage.input_tokens"])
                        outputs+=int(attrs["gen_ai.usage.output_tokens"])
                    else:
                        assert kind=="TOOL"
                        tools+=1
                        errors+=status=="ERROR"
                assert inputs+outputs-start==r["tokens"],tid
        nums=f"{inputs}|{outputs}|{errors}/{tools}" if v!="off" else "—|—|—"
        lines.append(f"|{v}|{len(times)}|{nums}|{min(times):.2f} / {median(times):.2f} / {max(times):.2f}|")
    return "\n".join(lines)


if __name__=="__main__":
    last=Path("eval/latest.txt").read_text().strip()
    with sqlite3.connect("file:mlflow.db?mode=ro",uri=True) as db:
        body=audit(db,"eval",["off","on","base","aa","candidate",last])
    Path("AUDIT.md").write_text("# Сверка с MLflow\n\n"+body+"\n\nВ off трейсинг отключён. Сводка содержит только сумму токенов.\n",encoding="utf8")
