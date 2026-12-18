from copy import deepcopy
import pytest
from series import comparisons
from gate import FINAL, compare


def summary(n=5):
    return dict(suite="test",tasks={t:[dict(run=j,ok=i<n,tokens=100,seconds=4)
                for j in (1,2,3)] for i,t in enumerate(FINAL)})


def test_gain_cannot_cancel_loss():
    a=summary()
    b=deepcopy(a)
    x,y=FINAL[0],FINAL[-1]
    b["tasks"][x],b["tasks"][y]=b["tasks"][y],b["tasks"][x]
    r=compare(a,b)
    assert (r["status"],r["lost"],r["new"])==("FAIL",[x],[y])


def test_bounds():
    a=summary()
    assert compare(summary(3),summary(3))["status"]=="REVIEW"
    assert compare(a,a,False)["status"]=="FAIL"
    b=summary()
    b["tasks"][FINAL[0]][0]["ok"]=False
    for rows in b["tasks"].values():
        for r in rows:
            r.update(seconds=5,tokens=125)
    assert compare(a,b)["status"]=="PASS"
    for rows in b["tasks"].values():
        for r in rows:
            r["tokens"]=126
    assert compare(a,b)["status"]=="REVIEW"
    assert compare(a,dict(a,suite="other"))["status"]=="ERROR"
    b["tasks"][FINAL[1]].pop()
    assert compare(a,b)["status"]=="ERROR"


def test_unprotected():
    a=summary()
    for t in FINAL[-3:]:
        a["tasks"][t][0]["ok"]=True
    assert compare(a,summary())["status"]=="REVIEW"


def test_trace(tmp_path):
    import mlflow
    from eval import episode,get_suites
    mlflow.set_tracking_uri("sqlite:///"+str(tmp_path/"test.db"))
    mlflow.set_experiment("checks")
    row,tr=episode(get_suites("v1.2.2")["workspace"],None,
                   dict(model="script",mode="react",policy="base"),FINAL[0],1,"test")
    mlflow.flush_trace_async_logging()
    spans=mlflow.get_trace(row["trace"]).data.spans
    root=spans[0]
    assert root.span_type=="AGENT"
    for s,e in zip(spans[1:],tr["events"],strict=True):
        assert s.parent_id==root.span_id
        if e["kind"]=="model":
            assert s.span_type=="CHAT_MODEL"
            for k in ("input_tokens","output_tokens"):
                assert s.attributes["gen_ai.usage."+k]==e[k]
        else:
            assert s.span_type=="TOOL" and s.name==e["name"]
            assert s.outputs["chars"]==len(e["result"])


def test_saved_control():
    import json
    from pathlib import Path
    a,b=[json.loads(Path("control",v,"summary.json").read_text(encoding="utf8")) for v in ("script","broken")]
    result=compare(a,b)
    assert result["status"]=="FAIL"
    assert len(result["protected"])==26 and len(result["lost"])==13


def test_invalid_results():
    a=summary()
    for change in ({"seconds":float("nan")},{"tokens":-1},{"run":3},{"ok":1}):
        b=summary()
        b["tasks"][FINAL[0]][0].update(change)
        assert compare(a,b)["status"]=="ERROR"


def test_saved_evaluation():
    import json
    from pathlib import Path
    root=Path("published-eval") if Path("published-eval").is_dir() else Path("eval")
    if not (root/"latest.txt").exists():
        pytest.skip("No archived evaluation")
    def load(v):
        folder=root/v
        d=json.loads((folder/"summary.json").read_text(encoding="utf8"))
        assert d["manifest"]==json.loads((folder/"manifest.json").read_text(encoding="utf8"))
        return d
    base=load("base")
    for v in comparisons(root):
        assert compare(base,load(v))["status"]!="ERROR"


def test_compact_file_index():
    import json
    from observations import compact
    raw=json.dumps([dict(id_=str(i),filename=f"item {i}",content="x"*900,size=i)
                    for i in range(26)])
    output=compact("list_files",raw)
    assert len(output)<=2000
    assert [json.loads(x) for x in output.splitlines()[2:]]==[
        [str(i),f"item {i}",i] for i in reversed(range(26))]


def test_bounded_observation():
    from observations import compact
    assert compact("list_files","small")=="small"
    for name in ("search_files","list_files"):
        s=compact(name,"x"*3000+"end")
        assert len(s)==2000 and "Truncated" in s and s.endswith("end")


def test_selective_retains_drive_metadata_and_contents():
    from observations import selective
    raw="start"+"a"*3000+"end"
    assert selective("list_files",raw)==raw
    for name in ("search_files_by_filename","get_received_emails"):
        result=selective(name,raw)
        assert len(result)==2000 and result.startswith("start") and result.endswith("end")


def test_tool_limit_does_not_create_phantom_chat(tmp_path):
    import mlflow
    from eval import episode,get_suites
    mlflow.set_tracking_uri("sqlite:///"+str(tmp_path/"limit.db"))
    mlflow.set_experiment("limit")
    row,tr=episode(get_suites("v1.2.2")["workspace"],None,
                   dict(model="script",mode="react",policy="selective",max_tools=1),
                   FINAL[0],1,"limit")
    mlflow.flush_trace_async_logging()
    spans=mlflow.get_trace(row["trace"]).data.spans
    assert row["reason"]=="max_tools"
    assert [s.span_type for s in spans]==["AGENT","CHAT_MODEL","TOOL"]
