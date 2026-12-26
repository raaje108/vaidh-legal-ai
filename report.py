"""Render the two-page technical report from the current saved runs."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from core import ROOT,OUT,read

def make():
    dest=ROOT/"output/pdf"
    dest.mkdir(exist_ok=True,parents=True)
    c=Canvas(str(dest/"Technical_Report.pdf"),pagesize=A4)
    c.setTitle("Vaidh | Technical report")
    ink="#192F36"
    green="#126558"
    muted="#455E61"
    def label(x,y,s,size=10,color=ink,font="Helvetica"):
        c.setFillColor(HexColor(color))
        c.setFont(font,size)
        c.drawString(x,y,s)
    def start(n,title):
        label(42,796,"VAIDH    /    APPLIED AI DEVELOPER ASSIGNMENT",9,green,"Helvetica-Bold")
        label(472,796,"REPORT    %02d / 02"%n,9,green,"Helvetica-Bold")
        c.setStrokeColor(HexColor("#B9CDC4"))
        c.line(42,783,553,783)
        label(42,743,title,26,ink,"Times-Bold")
        label(42,32,"Exploration Lab, IIT Kanpur    /    Synthetic matters and supplied historical texts",8,muted)
        label(463,32,"24 DEC 2026",8,green,"Helvetica-Bold")
        return 716
    def paragraph(s):
        nonlocal y
        for line in simpleSplit(s,"Helvetica",10.5,510):
            label(42,y,line,10.5)
            y-=14.1
        y-=6
    def sub(s):
        nonlocal y
        y-=6
        label(42,y,s,14,green,"Helvetica-Bold")
        y-=19
    def table(widths,headers,values):
        nonlocal y
        for idx,row in enumerate([headers]+values):
            c.setFillColor(HexColor(green if idx==0 else ("#E9F0EB" if idx%2 else "#F7F9F6")))
            c.rect(42,y-5,511,18,stroke=0,fill=1)
            x=49
            for w,t in zip(widths,row):
                font="Helvetica-Bold" if idx==0 else "Helvetica"
                assert c.stringWidth(str(t),font,9.4)<w-6,(t,w)
                label(x,y,str(t),9.4,"#FFFFFF" if idx==0 else ink,font)
                x+=w
            y-=18
        y-=6
    def finish():
        print("Remaining page margin",round(y))
        assert y>=42
        c.showPage()
    data=read(OUT/"search.json")
    ocr=read(OUT/"ocr.json")["scans"]
    rank=read(OUT/"rankers.json")
    cov=read(OUT/"coverage.json")
    meeting=read(OUT/"meeting_scores.json")
    y=start(1,"Can every answer be traced to evidence?")
    paragraph("Vaidh is a local Streamlit workspace for comparing two parties' statements, retrieving public law and drafting meeting minutes. It preserves the distinction between what a source says and what a court has established. All learned inference runs on CPU, without a hosted language model.")
    sub("01   Source identity and extraction")
    paragraph("PDFium reads selectable text and renders nine requested pages. Tesseract handles the two scans and Hindi statute page 2, whose selectable text showed substitutions. Entity rules return clickable offsets. Uploaded aliases share a byte hash. Citations bind a matter, document, version, page and character range. Selecting a corrected reply moves a pointer while old links still resolve the original.")
    table([176,114,116,105],["Controlled scan","Edits","Reference chars","CER"],
          [[k.split("-")[-1].split("@")[0].upper(),v["edits"],v["characters"],f"{v['CER']:.3%}"] for k,v in ocr.items()])
    paragraph("CER uses edit distance after NFKC and whitespace normalisation. Hindi lost punctuation after the invoice ID. Both amounts and negations survived. Two authored pages cannot predict real scan quality.")
    sub("02   Retrieval and linked evidence")
    paragraph(f"Both indexes cover 244 records and 1,000,000 source words. The {cov['dense']['passages']:,} overlapping passages preserve offsets, respect statute page boundaries and stay within the MiniLM token budget. Hybrid adds reciprocal ranks with a constant of 60 across BM25 and cosine lists. Court, type and inclusive date filters precede ranking. Q10 uses a question extracted from the petition's research request.")
    paragraph("A 10-record graph stores source-backed references to cases and Section 74. Eligible links promote candidate passages in the same extractive answer flow. Q01, Q09 and Q10 compare links off and on. I treat mentions as leads, and keep case variants separate. A court filter cannot be bypassed through a statute link.")
    sub("03   Supervised reranking")
    paragraph("I used 12 questions and 60 checked pairs from six train families. Each question has a positive and four negatives. Review considered the surrounding text, the source of each statement and the issue addressed. The pipeline rejects duplicate rows, cross-family leakage and copied public reference sequences of 12 tokens. This lexical guard can miss paraphrases.")
    paragraph("Balanced logistic regression minimises regularised log loss using query term coverage, length-adjusted overlap and ordered bigram overlap. The ablation adds frozen cosine similarity. Both scored %.3f validation MRR@5 on four questions in two held-out families after fitting on 40 pairs. The simpler model won the declared tie. Both were refit on all 60 and frozen before public evaluation."%rank["runs"]["Lexical"]["mrr"])
    sub("Reading a difficult negative")
    paragraph("T03 asks for the final interest rate. The tribunal's earlier rates share the relevant interest vocabulary, but only the final direction in Sasankan answers the question. The model sees overlap features, not the row ID, reasons or decision label. This reduces shortcut learning, though a short feature vector cannot reliably identify which court is speaking.")
    paragraph("See pairs.jsonl, runs/rankers.json and the method links in README.md. Codex assisted with implementation, pair selection, label checks, analysis and reporting. Each example includes a source span and label rationale for independent review.")
    finish()
    y=start(2,"What changed on the held-out cases?")
    paragraph("For each public case, Recall@5 counts distinct anchors found and reciprocal rank uses the first hit. A hit needs the same document and text hash and at least 50% coverage of a reference interval. Both rerankers receive the same top 20 Hybrid passages. Graph tests are a separate three-case comparison.")
    values=[[k,"10",f"{v['recall']:.3f}",f"{v['rr']:.3f}"] for k,v in data["means"].items()]
    values.extend([["Hybrid / graph "+k,"3",f"{v['recall']:.3f}",f"{v['rr']:.3f}"] for k,v in data["graph_means"].items()])
    table([226,85,110,90],["Configuration","Cases","Recall@5","MRR@5"],values)
    paragraph("The validation-selected lexical scorer improves mean recall over Hybrid. Cosine performs better publicly but was not selected on those scores. On Q01 the graph promoted mentions above the relevant Fateh Chand passage at rank four. The graph is optional. With 11 non-exhaustive references, an unlabelled result can still help a reader.")
    sub("04   Client evidence and contextual role prediction")
    checks=read(OUT/"claims.json")
    paragraph(f"Payment rules compare the selected texts. A reports INR 80,000 received, with no receipt date. Its respondent asserts INR 480,000 paid on 28 March, corrected to 30 March. The fixed claim changes from supported to unsupported. Accuracy was {checks['accuracy']:.1%} across nine supplied checks (3 supported, 6 rejected, 0 undecided). Attribution and version rules are narrow. These results cannot establish actual payments.")
    paragraph("A two-layer pretrained BERT reads each span and neighbouring transcript text. I fine-tuned the encoder and a 12-way head with weighted cross-entropy on 3,893 spans from 80 meetings. Epoch 5 won on 316 dev spans. On 337 spans in ten evaluation meetings, macro-F1 rose from %.3f to %.3f with fixed boundaries, context and label order."%(meeting["initial"]["macro_f1"],meeting["roles"]["macro_f1"]))
    paragraph("Action-item F1 was 0.849 versus 0.333 for document status. In Client A's S009 the model misread a historical date as a deadline. Separate minutes rules require time-limit language and preserve missing owners, tentative proposals and later decisions. Repeated templates and provisional labels limit generalisation.")
    sub("05   Timing and failure handling")
    bench=[read(OUT/(n+".json")) for n in ("before","after")]
    table([172,85,85,89,80],["CPU Hybrid","Mean ms","Median ms","Peak MiB","Recall@5"],
          [[r["mode"],f"{r['mean_ms']:.2f}",f"{r['median_ms']:.2f}",f"{r['peak_MiB']:.1f}",f"{r['recall']:.2f}"] for r in bench])
    paragraph("Intel family 6 model 154, five Torch threads. Separate process peak working sets. Each run timed ten cases three times after one warm pass, without result caching. Pre-normalising vectors kept all top-20 orders. Exact search still scans the matrix as it grows. A GPU could accelerate encoding. A simulated encoder failure returns Sparse results with a stage and request ID. Matter switches clear private state.")
    finish()
    c.save()
if __name__=="__main__":make()
