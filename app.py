from pathlib import Path
import math
from research.squad2_evaluate import normalize_answer

from flask import Flask, request, send_file

from engine import extract, search
from evidence import evaluate

app = Flask(__name__)
app.config.update(
    MAX_CONTENT_LENGTH=12 * 1024**2, TRUSTED_HOSTS=["127.0.0.1", "localhost"]
)


@app.get("/docs/<name>")
def demo_asset(name):
    if name not in {"theme.css", "theme.js", "index.html", "lab.html", "comparison.html"}:
        return "", 404
    return send_file(Path("docs") / name)


@app.get("/")
def home():
    return send_file("index.html")


@app.post("/ask")
def ask():
    if request.headers.get("X-Local") != "yes":
        return "Local requests only", 403
    try:
        q = request.form["q"].strip()
        if not q or len(q) > 160:
            return "Enter a question up to 160 characters.", 400
        files = [
            (f.filename, f.read()) for f in request.files.getlist("docs") if f.filename
        ]
        if not files:
            files = [
                (f.name, f.read_bytes()) for f in sorted(Path("samples").glob("*.txt"))
            ]
        if len(files)>8 or len({name for name,_ in files})!=len(files):
            return "Use up to eight files with distinct names.",400
        chunks = [c for name, raw in files for c in extract(name, raw)]
        if len(chunks)>600 or sum(len(c["text"]) for c in chunks)>1500000:
            return "Too much extracted text. Use fewer pages.",400
        t=float(request.form.get("t","6"))
        mode=request.form.get("mode","mini")
        if not math.isfinite(t) or abs(t)>20 or mode not in ("mini","roberta","both"):
            return "Invalid reader or threshold.",400
        hybrid = request.form.get("hybrid") == "on"
        result=search(q,chunks,threshold=t,hybrid=hybrid,name="roberta" if mode=="roberta" else "mini")
        result["retrieval"] = "hybrid" if hybrid else "tfidf"
        result["mode"]=mode
        result["type_check"] = request.form.get("guard") == "on"
        result["evidence_check"] = request.form.get("verify") == "on"
        result["answer"], result["reason"] = evaluate(
            q, result["best"], result["threshold"], result["type_check"], result["evidence_check"]
        )
        def key(hit):
            return normalize_answer(hit["answer"])
        sources = [result]
        if mode=="both" and result["best"]:
            second=search(q,chunks,threshold=t,hybrid=hybrid,name="roberta")
            sources.append(second)
            other=second["best"]
            second["answer"], result["second_reason"] = evaluate(
                q, other, t, result["type_check"], result["evidence_check"]
            )
            result["second"]=other
            result["second_hits"]=second["hits"]
            if result["answer"] and (not second["answer"] or not key(other) or key(other)!=key(result["best"])):
                result["answer"]=None
                result["reason"]="Both readers must pass the selected checks and agree on the answer."
        result["conflict"]=False
        if request.form.get("conflict")=="on" and result["answer"]:
            best=result["best"]
            if any(h["file"]!=best["file"] and h["margin"]>t and key(h)!=key(best) for source in sources for h in source["hits"]):
                result.update(conflict=True,answer=None,reason="Different documents produced competing candidates. Review the passages before relying on either.")
        return result
    except UnicodeDecodeError:
        return "Save your TXT file as UTF-8.",400
    except ValueError as e:
        return str(e), 400
    except Exception:
        app.logger.exception("Search failed")
        return "Check the document and model download. See terminal for details.", 500


@app.get("/comparison")
def comparison():
    return send_file("Comparison.html")

@app.get("/results")
def results():
    return send_file("research/dashboard.json")


@app.get("/dashboard")
def dashboard():
    return send_file("dashboard.html")


@app.get("/lab")
def lab():
    return send_file("EvidenceLab.html")


if __name__ == "__main__":
    app.run(port=8767, threaded=False)
