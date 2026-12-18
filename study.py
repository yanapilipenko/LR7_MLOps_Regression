"""One fixed protocol. A failed gate does not cancel the next experiment."""
import sys
import json
from pathlib import Path
from statistics import median
from eval import evaluate
from gate import compare,report


def read(v):
    return json.loads(Path(f"eval/{v}/summary.json").read_text(encoding="utf8"))


def run(profile):
    for v in ("off","on"):
        evaluate(v,1,profile,"eval")
    a,b=[read(v)["tasks"] for v in ("off","on")]
    times=[median(rows[0]["seconds"] for rows in d.values()) for d in (a,b)]
    mismatch=[t for t in a if any(a[t][0][k]!=b[t][0][k] for k in ("ok","tokens"))]
    Path("eval/tracing.md").write_text(f"# Цена трейсинга\n\nМедианы без и с MLflow — {times[0]:.3f} и {times[1]:.3f} с. Изменение {times[1]/times[0]-1:+.1%}. Расхождения по токенам или исходу — {mismatch}.\n",encoding="utf8")
    evaluate("base",3,profile,"eval")
    base=read("base")
    for step in ("aa","candidate","repair","compact","selective"):
        v=step if step!="repair" else ("fix" if result["lost"] else "short_rule_removed")
        evaluate(v,3,profile,"eval")
        candidate=read(v)
        result=compare(base,candidate)
        Path(f"eval/{step}.md").write_text(report(base,candidate,result),encoding="utf8")
        print(v,result,flush=True)
        if result["status"]=="ERROR":
            raise ValueError(result)
    Path("eval/latest.txt").write_text(v)


if __name__=="__main__":
    run(sys.argv[1] if len(sys.argv)>1 else "config.json")
