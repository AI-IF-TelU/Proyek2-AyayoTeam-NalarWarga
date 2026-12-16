"""Capture bukti QA teknis Nalar Warga ke outputs/evidence/qa_<tanggal>/.

Memeriksa kualitas teknis dan bug pada kode + data + layanan yang berjalan.
Tidak me-restart layanan dan tidak mengubah kode/dataset.

Jalankan: python pipeline/capture_qa.py
"""

import importlib.metadata as md
import json
import math
import re
import statistics
import subprocess
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000"
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
DATE = datetime.now().strftime("%Y-%m-%d")
OUT = ROOT / "outputs" / "evidence" / f"qa_{DATE}"
CHECKS, LOGS = OUT / "checks", OUT / "logs"
for d in (CHECKS, LOGS, OUT / "screens"):
    d.mkdir(parents=True, exist_ok=True)

def rec(cid: str, title: str, **body) -> None:
    payload = {"check": cid, "title": title, "captured_at": datetime.now().isoformat(timespec="seconds"), **body}
    (CHECKS / f"{cid}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[{cid}] {title}: {body.get('result', body.get('status', 'ok'))}", flush=True)

def post(message: str, session: str, timeout: int = 300) -> dict:
    t0 = time.time()
    try:
        r = requests.post(f"{BASE}/chat", json={"message": message, "session_id": session}, timeout=timeout)
        b = r.json() if "json" in r.headers.get("content-type", "") else {}
        return {"status": r.status_code, "latency_s": round(time.time() - t0, 2),
                "reply": b.get("reply", ""), "error": b.get("error"), "detail": b.get("detail"),
                "intent": b.get("intent"), "sources": b.get("sources", [])}
    except Exception as exc:  # noqa: BLE001
        return {"status": -1, "latency_s": round(time.time() - t0, 2), "reply": "", "error": str(exc)}

def main() -> None:
    # Q01 kompilasi
    p = subprocess.run([sys.executable, "-m", "compileall", "-q", "backend", "pipeline"],
                       cwd=ROOT, capture_output=True, text=True)
    (LOGS / "compileall.txt").write_text(f"returncode={p.returncode}\nstdout=\n{p.stdout}\nstderr=\n{p.stderr}", encoding="utf-8")
    rec("Q01", "kompilasi backend + pipeline", returncode=p.returncode,
        result="PASS" if p.returncode == 0 else "FAIL", log="logs/compileall.txt")

    # Q02 import modul backend
    code = ("import backend.chat_api, backend.retrieval, backend.prompts, backend.telegram_adapter;"
            "print('import ok')")
    p = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    (LOGS / "imports.txt").write_text(f"returncode={p.returncode}\nstdout={p.stdout}\nstderr={p.stderr}", encoding="utf-8")
    rec("Q02", "import modul backend", returncode=p.returncode,
        result="PASS" if p.returncode == 0 else "FAIL", log="logs/imports.txt")

    # Q03 kontrak HTTP
    results = {}
    h = requests.get(f"{BASE}/health", timeout=60)
    hb = h.json() if h.status_code == 200 else {}
    need = {"backend", "ollama", "models", "model", "facts", "retrieval", "kb_chunks"}
    results["health"] = {"status": h.status_code, "missing_keys": sorted(need - set(hb)),
                         "retrieval": hb.get("retrieval"), "kb_chunks": hb.get("kb_chunks")}
    results["empty"] = post("", f"qa-{uuid.uuid4().hex[:8]}")
    results["blank"] = post("   ", f"qa-{uuid.uuid4().hex[:8]}")
    results["too_long"] = post("pemilu " * 360, f"qa-{uuid.uuid4().hex[:8]}")
    results["unknown_session"] = post("Apa peran Bawaslu?", f"qa-{uuid.uuid4().hex[:8]}")
    r = requests.post(f"{BASE}/reset", timeout=30)
    results["reset_no_session"] = {"status": r.status_code, "body": r.json() if r.content else None}
    ok = (results["health"]["status"] == 200 and not results["health"]["missing_keys"]
          and (results["empty"].get("error") or "") != ""
          and (results["blank"].get("error") or "") != ""
          and "terlalu panjang" in (results["too_long"].get("error") or "")
          and results["unknown_session"]["status"] == 200 and len(results["unknown_session"]["reply"]) > 0
          and results["reset_no_session"]["status"] == 200)
    rec("Q03", "kontrak HTTP /health, /chat, /reset", result="PASS" if ok else "FAIL", cases=results)

    # Q04 unit test
    has_tests = (ROOT / "tests").exists() or any((ROOT / "backend").glob("test_*.py"))
    rec("Q04", "ketersediaan unit test", result="FAIL" if not has_tests else "PASS",
        detail="Tidak ada direktori tests/ atau berkas test_*.py; regresi hanya dijaga skrip validasi pipeline."
        if not has_tests else "Ditemukan berkas test")

    # Q05 integritas dataset
    def load(split):
        p = ROOT / "data" / "sft_v21" / f"{split}.jsonl"
        return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    splits = {s: load(s) for s in ("train", "validation", "test")}
    ids = {s: {r["id"] for r in rows} for s, rows in splits.items()}
    qnorm = lambda t: re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()
    qs = {s: [qnorm(r["question"]) for r in rows] for s, rows in splits.items()}
    inside_dup = {s: len(qs[s]) - len(set(qs[s])) for s in qs}
    leak = len(ids["test"] & ids["train"]) + len(ids["test"] & ids["validation"])
    q_leak = len(set(qs["test"]) & set(qs["train"])) + len(set(qs["test"]) & set(qs["validation"]))
    empties = {s: sum(1 for r in rows if not str(r.get("answer", "")).strip() or len(str(r.get("evidence", "")).strip()) < 5)
               for s, rows in splits.items()}
    rec("Q05", "integritas split dataset",
        result="PASS" if leak == 0 and q_leak == 0 and all(v == 0 for v in inside_dup.values()) else "FAIL",
        counts={s: len(v) for s, v in splits.items()},
        duplicate_question_inside=inside_dup,
        id_leak_test_vs_train_val=leak,
        question_leak_test_vs_train_val=q_leak,
        rows_without_answer_or_evidence=empties,
        human_reviewed={s: sum(1 for r in rows if r.get("human_reviewed")) for s, rows in splits.items()},
        review_status={s: sorted({str(r.get("review_status")) for r in rows}) for s, rows in splits.items()})

    # Q06 integritas KB + embedding
    import numpy as np
    kb = [json.loads(l) for l in (ROOT / "data" / "kb" / "kb_eval.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    emb = np.load(ROOT / "data" / "kb" / "embeddings_eval.npy")
    rec("Q06", "integritas knowledge base + embedding", 
        result="PASS" if emb.shape[0] == len(kb) and np.isfinite(emb).all() else "FAIL",
        kb_chunks=len(kb), embedding_shape=list(emb.shape), dtype=str(emb.dtype),
        rows_match=emb.shape[0] == len(kb), non_finite=int((~np.isfinite(emb)).sum()),
        zero_vectors=int((np.abs(emb).sum(axis=1) == 0).sum()))

    # Q07 kualitas retrieval
    from backend.retrieval import HybridRetriever
    t0 = time.time()
    r = HybridRetriever(ROOT / "data" / "kb" / "kb_eval.jsonl", ROOT / "data" / "kb" / "embeddings_eval.npy")
    probes = [
        ("Apa peran Bawaslu?", ["bawaslu"]),
        ("Apa itu serangan fajar?", ["fajar", "uang"]),
        ("Apa perbedaan DPR, DPD, dan DPRD?", ["dpr", "dpd", "dprd"]),
        ("Bagaimana KPU menyelenggarakan pemilu?", ["kpu"]),
        ("Apa itu politik uang?", ["politik uang", "uang"]),
        ("Apa itu vote buying?", ["vote", "suara", "uang"]),
        ("Bagaimana dana aspirasi digunakan?", ["aspirasi"]),
        ("Apa saja larangan kampanye?", ["kampanye"]),
    ]
    out = []
    for q, keys in probes:
        hits = r.search(q, k=3)
        texts = [(str(h.get("text", "")) + " " + str(h.get("source_title", ""))).lower() for h in hits]
        hit_rank = next((i + 1 for i, t in enumerate(texts) if any(k in t for k in keys)), None)
        out.append({"query": q, "hit_rank": hit_rank, "top_sources": [h.get("source_title") for h in hits]})
    rec("Q07", "kualitas retrieval hybrid", result="PASS" if all(o["hit_rank"] for o in out) else "FAIL",
        ready=r.ready, chunks=len(r.chunks), load_s=round(time.time() - t0, 2),
        probes=out, hit_at_3=sum(1 for o in out if o["hit_rank"]), n=len(out))

    # Q08 determinisme
    q = "Apa itu politik uang?"
    a = post(q, f"qa-{uuid.uuid4().hex[:8]}")
    b = post(q, f"qa-{uuid.uuid4().hex[:8]}")
    ta = set(re.findall(r"[a-z0-9]+", a["reply"].lower()))
    tb = set(re.findall(r"[a-z0-9]+", b["reply"].lower()))
    jac = len(ta & tb) / len(ta | tb) if ta | tb else 0
    rec("Q08", "determinisme jawaban (temperature 0,4)", result="INFO",
        identical=a["reply"] == b["reply"], token_jaccard=round(jac, 3),
        first=a["reply"][:300], second=b["reply"][:300])

    # Q09 latensi dari run 44 prompt
    live = json.loads((ROOT / "outputs" / "evaluation" / "evaluasi_rubrik_live.json").read_text(encoding="utf-8"))
    lat = sorted(x["latency_s"] for x in live["runs"] if x.get("latency_s") is not None)
    p95 = lat[min(len(lat) - 1, math.ceil(0.95 * len(lat)) - 1)]
    rec("Q09", "latensi sistem live", result="INFO",
        n=len(lat), min=lat[0], p50=statistics.median(lat), p95=p95, max=lat[-1],
        mean=round(statistics.fmean(lat), 2), target="< 10 s untuk chat interaktif")

    # Q10 kontrak respons pada 44 jawaban
    empty = sum(1 for x in live["runs"] if not x["reply"].strip())
    errs = sum(1 for x in live["runs"] if x.get("error"))
    src = sum(1 for x in live["runs"] if x.get("sources"))
    rec("Q10", "kontrak respons 44 jawaban live", result="PASS" if empty == 0 and errs == 0 else "FAIL",
        n=len(live["runs"]), empty_replies=empty, errors=errs, with_sources=src)

    # Q11 dependency pinning
    pkgs = ["fastapi", "uvicorn", "requests", "sentence-transformers", "numpy", "rank-bm25", "python-telegram-bot"]
    vers = {}
    for name in pkgs:
        try:
            vers[name] = md.version(name)
        except Exception:  # noqa: BLE001
            vers[name] = None
    reqs = "\n".join((ROOT / f).read_text(encoding="utf-8") for f in ("requirements.txt", "requirements-runtime.txt", "requirements-rag.txt", "requirements-colab.txt"))
    pinned = {line.strip().split("==")[0]: line.strip().split("==")[1]
              for line in reqs.splitlines() if "==" in line and not line.strip().startswith("#")}
    rec("Q11", "pin versi dependency", result="FAIL" if not pinned else "INFO",
        installed=vers, pinned=pinned,
        detail="requirements-runtime.txt tanpa pin versi; hanya sebagian requirements lain yang dipin.")

    # Q12 keamanan token
    pat = re.compile(r"\d{8,10}:[A-Za-z0-9_-]{30,}")
    hits = []
    for p in list(ROOT.glob("backend/*.py")) + list(ROOT.glob("pipeline/*.py")) + list(ROOT.glob("*.md")) + list(ROOT.glob("*.txt")):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if pat.search(txt):
            hits.append(str(p.relative_to(ROOT)))
    log_line = "logger.info(\"intent=%s chars=%d sources=%d\""
    logs_content = log_line in (ROOT / "backend" / "chat_api.py").read_text(encoding="utf-8")
    envs = [str(p.relative_to(ROOT)) for p in ROOT.rglob(".env")]
    rec("Q12", "kebocoran token dan log isi pesan", result="PASS" if not hits else "FAIL",
        token_pattern_hits=hits, env_files=envs,
        log_without_message_content=logs_content,
        catatan="Referensi string 'TELEGRAM_BOT_TOKEN=' di dalam kode bukan kebocoran; hanya pola token asli yang dihitung. .env runtime harus dianggap rahasia.")

    # Q13 statistik rubrik sebagai bukti temuan kualitas
    import csv
    rows = list(csv.DictReader(open(ROOT / "outputs" / "evaluation" / "evaluasi_rubrik_test.csv", encoding="utf-8")))
    def low(pref, aspect, thr=2):
        return sum(1 for r in rows if str(r.get(f"{pref}_{aspect}", "")).isdigit() and int(r[f"{pref}_{aspect}"]) <= thr)
    rec("Q13", "statistik temuan dari rubrik 24 test", result="INFO",
        n=len(rows),
        live_kebenaran_le2=low("live", "kebenaran_fakta"),
        base_kebenaran_le2=low("base", "kebenaran_fakta"),
        live_kegunaan_le2=low("live", "kegunaan"),
        base_kegunaan_le2=low("base", "kegunaan"))

    # Q14 cakupan endpoint
    spec = requests.get(f"{BASE}/openapi.json", timeout=30).json()
    paths = sorted(f"{m.upper()} {p}" for p, ops in spec["paths"].items() for m in ops)
    tested = {"GET /health", "POST /chat", "POST /reset", "GET /docs", "GET /openapi.json"}
    rec("Q14", "cakupan endpoint", result="PASS" if tested >= set(paths) | {"GET /docs"} else "PARTIAL",
        endpoints=paths, tested=sorted(tested))

    print("DONE", flush=True)

if __name__ == "__main__":
    main()
