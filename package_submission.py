"""Only allowlisted project files enter the submission. Base weights are fetched separately."""
from zipfile import ZipFile,ZIP_DEFLATED
from core import ROOT,OUT

FILES="""README.md project-cover.svg review-preview.png start.cmd requirements.txt requirements-lock.txt .streamlit/config.toml
app.py core.py documents.py encoder.py evaluate.py fetch.py assets.lock.json indexer.py
meeting.py ranking.py research.py review.py annotations.py pairs.jsonl replay.py
report.py test_vaidh.py package_submission.py""".split()
ARTIFACTS="""after.json before.json claims.json controlled-ocr-en_v1.json controlled-ocr-hi_v1.json
coverage.json dense.npy graph.json initial.safetensors matter-a-petition_v1.json
matter-a-response_v1.json matter-a-response_v2.json matter-b-note_v1.json
matter-b-response_v1.json meeting_scores.json ocr.json parts.jsonl predictions.jsonl
rankers.json roles.safetensors search.json statute-contract-extract-source_download-snapshot.json
statute-contract-source-hi_download-snapshot.json training.json""".split()

def package():
    report=ROOT/"output/pdf/Technical_Report.pdf"
    if not report.is_file(): report=ROOT/"Technical_Report.pdf"
    target=ROOT/"Vaidh_Code.zip"
    with ZipFile(target,"w",compression=ZIP_DEFLATED,compresslevel=5) as z:
        for p in [ROOT/x for x in FILES]+[OUT/x for x in ARTIFACTS]:
            if not p.resolve().is_relative_to(ROOT):
                raise ValueError("External path")
            z.write(p,p.relative_to(ROOT))
        z.write(report,"Technical_Report.pdf")
    with ZipFile(target) as z:
        if z.testzip() is not None: raise ValueError("ZIP verification failed")
        print(len(z.namelist()),"files",target.stat().st_size,"bytes")
if __name__=="__main__":package()
