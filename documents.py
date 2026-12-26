"""Immutable source registry. Uploaded names are display aliases, never filesystem paths."""
import re
import threading
import unicodedata
from functools import lru_cache
import pypdfium2 as pdf
from rapidfuzz.distance import Levenshtein
from core import A,B,ASSETS,OUT,read,source,sha,authorize,rows,save

LOCK=threading.RLock()
MANIFEST=read(source("data/document_manifest.json"))
PUBLIC=MANIFEST["public_raw_documents"]
PRIVATE=MANIFEST["private_matter_documents"]
PAGES={r["path"]:r["pages"][0] for r in read(source("data/required_inputs.json"))["pdf_processing_samples"]}
SAMPLES=[r for r in PUBLIC if r["path"] in PAGES]+PRIVATE
DUP=read(source("data/required_inputs.json"))["duplicate_check"]
def sid(row):
    return row["document_id"]+"@"+row["version_id"]
REG={sid(r):r for r in SAMPLES}

def normalized(text):
    return " ".join(unicodedata.normalize("NFKC",text).split())

def resolve(matter,key):
    item=REG.get(key)
    if not item:
        raise PermissionError("Unknown document")
    authorize(matter,item.get("matter_id","public"))
    return item

def original(matter,key):
    r=resolve(matter,key)
    data=source(r["path"]).read_bytes()
    if sha(data)!=r["sha256"]:
        raise ValueError("Source hash mismatch")
    return data

def page_image(data,page=1,width=1450,native=False):
    if len(data)>16*1024**2 or not data.startswith(b"%PDF-"):
        raise ValueError("Please supply a PDF under 16 MiB.")
    with LOCK, pdf.PdfDocument(data) as doc:
        if not 1<=page<=len(doc) or len(doc)>500:
            raise ValueError("Page outside supported range")
        p=doc[page-1]
        w,h=p.get_size()
        if not (0.1<w/h<10 and 0<w<=14400 and 0<h<=14400):
            raise ValueError("Unsupported page dimensions")
        image=p.render(scale=min(width/w,3000/h)).to_pil().copy()
        if not native:
            return image
        text=p.get_textpage().get_text_range().replace("\r\n","\n")
        if len(text)>150000:
            raise ValueError("Too much text for one page")
        return image,text

def extract(data,page=1,language="en",force=False):
    image,native=page_image(data,page,2200,True)
    use_ocr=force or len(native.strip())<30 or "\ufffd" in native
    text=native
    if use_ocr:
        from tesserocr import PyTessBaseAPI, PSM
        with PyTessBaseAPI(path=str(ASSETS/"ocr"),lang="hin+eng" if language=="hi" else "eng",psm=PSM.SINGLE_BLOCK) as engine:
            engine.SetImage(image.convert("RGB"))
            text=engine.GetUTF8Text()
    if not text.strip():
        raise ValueError("No readable text on this page")
    return dict(page=page,text=text,native=native,method="OCR" if use_ocr else "Native",digest=sha(data))

def process(key):
    r=REG[key]
    data=original(r.get("matter_id",A),key)
    return extract(data,PAGES.get(r["path"],1),r["language"],r["language"]=="hi" or "controlled-" in key)

def prepare():
    refs={r["document_id"]:r for r in rows("references/ocr_ground_truth")}
    results={}
    for key,r in REG.items():
        x=process(key)
        print(key,x["method"],len(x["text"]),flush=True)
        save(OUT/(key.replace("@","_")+".json"),x)
        if r["document_id"] in refs:
            gold=normalized(refs[r["document_id"]]["reference_text"])
            dist=Levenshtein.distance(gold,normalized(x["text"]))
            results[key]={"edits":dist,"characters":len(gold),"CER":dist/len(gold)}
    hashes=[sha(source(DUP[k]).read_bytes()) for k in ("original","alias")]
    save(OUT/"ocr.json",dict(scans=results,hashes=hashes,identical=hashes[0]==hashes[1]))
    print(results)

def get_page(matter,key):
    resolve(matter,key)
    page=read(OUT/(key.replace("@","_")+".json"))
    if page["digest"]!=REG[key]["sha256"]:
        raise ValueError("Stale page")
    return page

def upload(matter,name,data,page=1,language="en",force=False):
    authorize(matter,matter)
    if language not in ("en","hi") or not re.fullmatch(r"[^\\/:<>\x00-\x1f]{1,140}\.pdf",name,re.I):
        raise ValueError("Invalid file name or language")
    digest=sha(data)
    for key,r in REG.items():
        if digest==r["sha256"]:
            resolve(matter,key)
            if page==PAGES.get(r["path"],1) or r["path"] in PAGES:
                return key,get_page(matter,key)
    return "upload-"+digest+"-p"+str(page),extract(data,page,language,force)

DATE=r"\b\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{4}\b"
MONEY=r"(?:INR|Rs\.?|₹)\s*([\d,]+(?:\.\d+)?)"
PATTERNS={
    "Amount":MONEY+r"|\b[\d,]+\s*रुपये",
    "Date":DATE,
    "Law":r"\b(?:Section|Article|Sec\.|s\.)\s*\d+[A-Za-z]?\b|\b\d{1,3}\.\s+[A-Z][a-z]+(?: [a-z]+){1,5}|\b(?:Indian )?Contract Act\b",
    "Name":r"\b[A-Z][a-z]{2,}(?: [A-Z][a-z]{2,}){1,3}\b",
    "Invoice":r"\b(?:INV|OCR)-\d{4}-\d+\b"
}

def entities(text):
    for label,pattern in PATTERNS.items():
        for m in re.finditer(pattern,text):
            yield dict(label=label,start=m.start(),end=m.end(),quote=m[0])

def sentences(text):
    for m in re.finditer(r"[^.!?]+(?:[.!?]+|$)",text):
        s=m[0].strip()
        if s:
            yield m.start()+len(m[0])-len(m[0].lstrip()),s

def payment(text):
    values=dict(status=None,amount=None,date=None)
    cites={}
    def put(field,value,a,s):
        values[field]=value
        cites[field]=(a,a+len(s))
    for a,s in sentences(text):
        t=normalized(s)
        if re.search(r"\b(?:corrects|correction|invoice was issued|was due|payment reference)\b",t,re.I):
            continue
        if re.search(r"(does not state|not recorded|not specified|no date)",t,re.I) and not values["date"]:
            put("date",None,a,s)
            continue
        if re.search(r"(?:payment was completed in full|fully paid|paid in full)",t,re.I) and not re.search(r"\b(?:not|denies)\b",t,re.I):
            put("status","Full",a,s)
        m=re.search(r"\b(?:received|paid)\s+(?:only\s+)?"+MONEY,t,re.I) or re.search(MONEY+r"\s+(?:was |has been )?(?:paid|received)\b",t,re.I)
        if m and not re.search(r"\b(?:not|never|denies)\b",t[:m.end()],re.I):
            amount=float(m[1].replace(",",""))
            put("amount",amount,a,s)
            if "only" in t.lower() or "remains unpaid" in t.lower():
                put("status","Partial",a,s)
            date=re.search(r"\bon\s+("+DATE+")",t[m.start():],re.I)
            if date:
                put("date",date[1],a,s)
    return values,cites

def derive(text):
    t=normalized(text)
    m=re.search(r"(?:research (?:on |into )?whether|question is whether|issue is whether)\s+([^.?]{10,320})",t,re.I)
    if m:
        issue=m[1].strip()
        issue=re.sub(r"\b(prevents|bars|precludes)\b",lambda x:x[1][:-1],issue,count=1)
        if re.search(r"\b(prevent|bar|preclude)\b",issue):
            return "Does "+issue+"? Consider both voluntary settlement and disputed discharge." if "no-dues" in issue.lower() else "Does "+issue+"?"
        return "What do the sources say about whether "+issue+"?"
    for _,s in sentences(t):
        if re.search(r"dispute|breach|claim|arbitration|penalty",s,re.I):
            return "Which authorities address this issue? "+s[:350]
    raise ValueError("No research issue identified. Enter a question manually.")

def invoice(matter,current,question):
    authorize(matter,matter)
    keys=[sid(r) for r in PRIVATE if r["matter_id"]==matter and
          (r["document_id"]!="matter-a-response" or r["version_id"]==current)]
    match=re.search(PATTERNS["Invoice"],question.upper())
    result=[]
    for key in keys:
        text=get_page(matter,key)["text"]
        if match and match[0] not in text:
            continue
        fields,links=payment(text)
        result.append((key,fields,links))
    return result

if __name__=="__main__":
    prepare()
