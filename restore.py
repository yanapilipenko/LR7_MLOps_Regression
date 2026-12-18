"""Rebase MLflow artifact paths after extracting the Colab archive."""
import sqlite3
from pathlib import Path


def restore(root):
    root=Path(root).resolve()
    if not (root/"mlflow.db").is_file() or not (root/"mlruns").is_dir():
        raise FileNotFoundError("Extract mlflow.db and mlruns together first")
    with sqlite3.connect(root/"mlflow.db") as db:
        for i,location in db.execute("SELECT experiment_id,artifact_location FROM experiments").fetchall():
            if "://" in location and not location.startswith("file:"):
                continue
            folder=root/"mlruns"/str(i)
            db.execute("UPDATE experiments SET artifact_location=? WHERE experiment_id=?",(folder.as_uri(),i))
            for (tid,) in db.execute("SELECT request_id FROM trace_info WHERE experiment_id=?",(i,)).fetchall():
                dest=folder/"traces"/tid/"artifacts"
                if dest.is_dir():
                    db.execute("UPDATE trace_tags SET value=? WHERE request_id=? AND key='mlflow.artifactLocation'",(dest.as_uri(),tid))
            for (uid,) in db.execute("SELECT run_uuid FROM runs WHERE experiment_id=?",(i,)).fetchall():
                dest=folder/uid/"artifacts"
                if dest.is_dir():
                    db.execute("UPDATE runs SET artifact_uri=? WHERE run_uuid=?",(dest.as_uri(),uid))


if __name__=="__main__":
    restore(".")
