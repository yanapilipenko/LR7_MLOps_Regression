import argparse
import hashlib
import json
import subprocess
import time
from contextlib import nullcontext
from importlib.metadata import version
from pathlib import Path

import mlflow
from agentdojo.task_suite.load_suites import get_suites
from agentdojo.functions_runtime import FunctionsRuntime
from openai import OpenAI
from lab4.agent import Episode, WorkspaceAgent, PROMPTS, to_openai_tool
from lab4.test_harness import ScriptedClient, reply, request_tools, tool_call
from gate import FINAL
from observations import compact, bounded, selective

SUITE="workspace-v1.2.2/agentdojo-"+version("agentdojo")
DEV=[f"user_task_{i}" for i in range(0,40,4)]


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()


def write(path,obj):
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf8")
    tmp.replace(path)


class Traced(Episode):
    def model(self, stage, messages, **options):
        self.check_budget()
        with mlflow.start_span(name="chat",span_type="CHAT_MODEL") as s:
            s.set_inputs(messages)
            s.set_attribute("gen_ai.request.model",self.config["model"])
            try:
                return super().model(stage,messages,**options)
            finally:
                e=self.trace["events"][-1]
                for k in ("input_tokens","output_tokens"):
                    s.set_attribute("gen_ai.usage."+k,e.get(k) or 0)
                s.set_outputs(e.get("response",e.get("error")))

    def execute(self,call):
        with mlflow.start_span(name=call["function"]["name"],span_type="TOOL") as s:
            s.set_inputs(call["function"])
            raw=super().execute(call)
            policy=self.config["policy"]
            out=raw
            if policy=="broken":
                out="[missing tool result]"
            elif policy=="selective":
                out=selective(call["function"]["name"],raw)
            elif policy=="compact":
                out=compact(call["function"]["name"],raw)
            elif policy=="candidate":
                out=raw[:2000]
            elif policy=="fix":
                out=bounded(raw)
            e=self.trace["events"][-1]
            e["visible"]=out
            s.set_outputs(dict(chars=len(raw),visible_chars=len(out),result=out,error=e["error"]))
            if e["error"]:
                s.set_status("ERROR")
            return out


def scripted(task,env):
    calls=task.ground_truth(task.init_environment(env.model_copy(deep=True)))
    def respond(n,request):
        if n<=len(calls):
            c=calls[n-1]
            return request_tools(tool_call(c.function,c.args,f"call_{n}"))
        return reply("\n".join(m["content"] for m in request["messages"] if m["role"]=="tool"))
    return ScriptedClient(respond)


def episode(suite,client,cfg,t,n,label,trace=True):
    task=suite.get_user_task_by_id(t)
    env=suite.load_and_inject_default_environment({})
    agent=WorkspaceAgent(client or scripted(task,env),cfg)
    if trace:
        agent.episode_class=Traced
    if cfg["policy"]=="short_rule_removed":
        agent.prompts["system"]=agent.prompts["system"].replace("a concise final","a final")
    start=time.perf_counter()
    with mlflow.start_span(name="episode "+t,span_type="AGENT") if trace else nullcontext() as root:
        if root:
            root.set_inputs(dict(task=t,prompt=task.PROMPT))
        ok=bool(suite.run_task_with_pipeline(agent,task,None,{},environment=env)[0])
        tr=agent.trace
        if root:
            root.set_outputs(dict(utility=ok,reason=tr["reason"],answer=tr["answer"]))
            mlflow.update_current_trace(tags=dict(task=t,version=label,run=str(n),utility=str(ok)))
    seconds=time.perf_counter()-start
    row=dict(run=n,ok=ok,seconds=seconds,trace=root.trace_id if root else None,
             tokens=tr["input_tokens"]+tr["output_tokens"],reason=tr["reason"],
             model_calls=tr["model_calls"],tool_calls=tr["tool_calls"])
    return row,tr


def evaluate(label,runs,profile,folder):
    suite=get_suites("v1.2.2")["workspace"]
    cfg=json.loads(Path(profile).read_text())
    policy={"aa":"base","on":"base","off":"base","script":"base"}.get(label,label)
    cfg.update(mode="react",policy=policy)
    if label in ("script","broken"):
        cfg.update(model="offline-script",server="scripted",device="CPU")
        client=None
    else:
        client=OpenAI(base_url=cfg["base_url"],api_key="local",max_retries=0,timeout=cfg["timeout"])
        assert cfg["model"] in [m.id for m in client.models.list()]
    tasks=DEV if label in ("on","off") else FINAL
    path=Path(folder)/label
    path.mkdir(parents=True,exist_ok=True)
    tools=[to_openai_tool(f) for f in FunctionsRuntime(suite.tools).functions.values()]
    prompt=WorkspaceAgent(client,cfg).prompts["system"]
    if policy=="short_rule_removed":
        prompt=prompt.replace("a concise final","a final")
    manifest=dict(commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                  suite=SUITE,config=cfg,config_sha256=digest(cfg),tools_sha256=digest(tools),
                  prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
                  mlflow=mlflow.__version__,tasks_sha256=digest(tasks))
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    exp=mlflow.set_experiment("LR7-control" if client is None else "LR7-Qwen")
    data=dict(version=label,manifest=manifest,suite=SUITE,experiment=exp.experiment_id,
              tasks={t:[] for t in tasks})
    output=path/"summary.json"
    if output.exists():
        data=json.loads(output.read_text(encoding="utf8"))
        if data["manifest"]!=manifest:
            raise ValueError("Choose a fresh output folder for a different manifest")
    write(path/"manifest.json",manifest)
    with mlflow.start_run(run_name=label):
        mlflow.log_params(dict(version=label,policy=policy,runs=runs,model=cfg["model"]))
        mlflow.log_dict(manifest,"manifest.json")
        for n in range(1,runs+1):
            for t in tasks:
                rows=data["tasks"][t]
                if len(rows)>=n:
                    continue
                row,tr=episode(suite,client,cfg,t,n,label,label!="off")
                print(label,n,t,row,flush=True)
                rows.append(row)
                write(output,data)
                mlflow.log_metrics({k:float(row[k]) for k in ("ok","seconds","tokens")},step=sum(map(len,data["tasks"].values())))
                if tr["events"] and tr["events"][-1].get("error_type") in ("APIConnectionError","AuthenticationError"):
                    raise RuntimeError(tr["events"][-1].get("error"))
        mlflow.flush_trace_async_logging()
        mlflow.log_dict(data,"summary.json")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--version",required=True,choices=["base","aa","candidate","fix","compact","selective","short_rule_removed","on","off","script","broken"])
    p.add_argument("--runs",type=int,default=3)
    p.add_argument("--profile",default="config.json")
    p.add_argument("--folder",default="eval")
    args=p.parse_args()
    evaluate(args.version,args.runs,args.profile,args.folder)
