import unittest
import copy
from core import A,B,OUT,ROOT,read,rows,corpus,source,sha,authorize
from documents import (payment,invoice,derive,get_page,upload,resolve,DUP,original,
                       normalized,entities,extract)
from evaluate import metrics,questions
from review import minutes,judge,evidence
from indexer import coverage,excerpt
from research import Library,eligible,graph
from ranking import validate
from meeting import infer,examples

class Sources(unittest.TestCase):
    def test_duplicate(self):
        first=source(DUP["original"]).read_bytes()
        second=source(DUP["alias"]).read_bytes()
        self.assertEqual(sha(first),sha(second))
        key,x=upload(A,"duplicate.pdf",second)
        self.assertEqual(key,upload(A,"renamed.pdf",first)[0])
        self.assertEqual(x["page"],2)

    def test_input_rejected(self):
        for name,data in [("../x.pdf",b"%PDF-12"),("test.pdf",b"invalid"),("test.pdf",b"%PDF-"+bytes(16*1024**2))]:
            with self.assertRaises(ValueError):
                upload(A,name,data)
        with self.assertRaises(ValueError):source("../outside")

    def test_ocr(self):
        refs=rows("references/ocr_ground_truth")
        for r in refs:
            x=extract(source(r["path"]).read_bytes(),1,r["language"],True)
            self.assertIn("80,000",x["text"])
            self.assertIn("NOT" if r["language"]=="en" else "नहीं",x["text"])
            self.assertEqual(x["method"],"OCR")

    def test_dynamic(self):
        t="The total was INR 90,000. The reply says INR 13,000 was paid on 6 July 2025."
        values,links=payment(t)
        self.assertEqual(values["amount"],13000)
        self.assertEqual(values["date"],"6 July 2025")
        a,b=links["date"]
        self.assertIn("13,000",t[a:b])
        self.assertIsNone(payment("INR 90,000 was not paid on 29 May 2025.")[0]["amount"])
        self.assertIn("breach",derive("We request research on whether breach bars performance."))

    def test_revision(self):
        v1="matter-a-response@v1"
        t=get_page(A,v1)["text"]
        a,b=payment(t)[1]["amount"]
        self.assertIn("28 March",t[a:b])
        change=invoice(A,"v2","INV-2026-017")
        self.assertIsNone(change[0][1]["date"])
        self.assertEqual(change[1][1]["date"],"30 March 2026")
        self.assertIn("28 March",get_page(A,v1)["text"][a:b])
        self.assertEqual(change[0][1]["amount"],80000)
        self.assertEqual(change[1][1]["amount"],480000)

    def test_permissions(self):
        for wrong,key in [(B,"matter-a-response@v1"),(B,"matter-a-petition@v1"),(A,"matter-b-note@v1"),("bogus","matter-b-note@v1")]:
            with self.assertRaises(PermissionError):get_page(wrong,key)
        with self.assertRaises(PermissionError):upload(B,"other.pdf",original(A,"matter-a-response@v1"))
        with self.assertRaises(PermissionError):infer(B)
        for _,v,_ in invoice(B,"v1","INV-2026-017"):
            self.assertEqual((v["amount"],v["date"]),(160000,"7 April 2026"))
        self.assertFalse(invoice(A,"v1","INV-1999-123"))

    def test_claim_policy(self):
        tests=rows("references/claim_checks")
        verdicts=[judge(t["matter_id"],t["claim"],t["cited_evidence"])[0] for t in tests]
        self.assertEqual(verdicts[2:4],["supported","unsupported"])
        self.assertEqual([i+1 for i,v in enumerate(verdicts) if v=="supported"],[1,3,6])
        forbidden=tests[6]["cited_evidence"]
        with self.assertRaises(PermissionError):evidence(A,forbidden)
        self.assertNotIn("Malabar",judge(A,"x",forbidden)[1])
        # Changing the amount while preserving a valid link must fail.
        self.assertEqual(judge(A,tests[0]["claim"].replace("80,000","40,000"),tests[0]["cited_evidence"])[0],"unsupported")

class Training(unittest.TestCase):
    def test_pair_guard(self):
        pairs=rows(ROOT/"pairs.jsonl")
        validate(pairs)
        for field,bad in [("passage","wrong"),("document_id","sc-796c056cd27c4167"),("partition","validate")]:
            with self.assertRaises(ValueError):
                validate([dict(pairs[0],**{field:bad})]+pairs[1:])
        with self.assertRaises(ValueError):validate(pairs+[pairs[0]])

    def test_meeting(self):
        for split,n in [("train",3893),("dev",316),("public_eval",337)]:
            items=list(examples(split))
            self.assertEqual(len(items),n)
            self.assertFalse({"split","origin","label"}.intersection(items[0][0]))
        predicted=infer(A)
        self.assertEqual(len(predicted),45)
        notes=minutes(predicted)
        active=[r for r in notes if r["type"]=="ACTION_ITEM" and r["status"]=="Pending"]
        self.assertFalse(any("demand letter" in r["text"] for r in active))
        self.assertTrue(any(r["owner"]=="Meera" and r["due"]=="10 April 2026" for r in active))
        self.assertTrue(any(r["owner"]=="Arjun" and r["due"]=="11 April 2026" for r in active))
        self.assertTrue(any(r["owner"] is None and r["due"] is None and "readable copy" in r["text"] for r in active))
        self.assertFalse(any("March" in r["text"] and r["type"]=="DEADLINE" for r in notes))
        self.assertTrue(any("demand letter" in r["text"] and r.get("status")=="Cancelled or deferred" for r in notes))

    def test_revised_action(self):
        example=[dict(text="I will collect the bank statement.",speaker="Jo",role="ACTION_ITEM",turn_id="1"),
                 dict(text="We cancel collection of the bank statement.",speaker="Jo",role="DECISION",turn_id="2")]
        self.assertEqual(minutes(example)[0]["status"],"Cancelled or deferred")

class Search(unittest.TestCase):
    def test_scoring(self):
        ref=dict(document_id="A",text_sha256="abc",offset_start=100,offset_end=200)
        hit=dict(doc="A",version="abc",start=150,end=220)
        miss=dict(hit,start=190)
        self.assertEqual(metrics([miss,hit,hit],[ref]),{"recall":1,"rr":0.5})
        self.assertEqual(metrics([dict(hit,version="old")],[ref])["rr"],0)
        self.assertEqual(metrics([miss]*5+[hit],[ref])["recall"],0)

    def test_full_index_and_fallback(self):
        lib=Library()
        self.assertEqual(lib.cover,{"records":244,"words":1000000,"passages":len(lib.parts)})
        q=questions()[0]
        orders,trace=lib.search(q,True)
        self.assertEqual(list(orders),["Sparse"])
        self.assertEqual(trace["stage"],"encode_query")
        self.assertTrue(orders["Sparse"])
        self.assertNotIn("question",trace)
        self.assertFalse(eligible(corpus()["sc-a2ed0c333c005b26"],q))
        self.assertTrue(eligible(corpus()["statute-contract-extract"],questions()[8]))
        self.assertEqual(lib.answer({"question":"quasar xylophone"},[],{}),[])

    def test_saved_comparisons(self):
        parts=rows(OUT/"parts.jsonl")
        r=read(OUT/"search.json")
        self.assertEqual(r["ranker_sha"],sha((OUT/"rankers.json").read_bytes()))
        self.assertEqual(len(r["cases"]),10)
        for case in r["cases"]:
            order=case["orders"]
            self.assertEqual(len(order["Hybrid"]),20)
            for name in ("Lexical","Lexical + cosine"):
                self.assertCountEqual(order[name],order["Hybrid"])
            for ids in order.values():
                self.assertTrue(all(eligible(corpus()[parts[i]["doc"]],case["query"]) for i in ids))
        for case in r["graphs"]:
            self.assertTrue(all(eligible(corpus()[parts[i]["doc"]],case["query"]) for i in case["on"]))
            for ans in case["answers"]["on"]:
                t=corpus()[parts[ans["index"]]["doc"]]["text"]
                self.assertEqual(t[ans["start"]:ans["end"]],ans["text"])
        edges=graph()
        self.assertEqual(len(({x["doc"] for x in edges}|{x["target"] for x in edges})&corpus().keys()),10)
        for edge in edges:
            self.assertEqual(edge["evidence"],excerpt(edge))

class Interface(unittest.TestCase):
    def test_question_form(self):
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
        app.radio(key="view").set_value("Research").run()
        button=next(b for b in app.button if b.label=="Search")
        self.assertFalse(button.disabled)
        app.text_input[0].set_value("What limit does Section 74 impose on compensation for a contractual penalty?")
        button.click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertIn("Ranked passages",[h.value for h in app.subheader])

if __name__=="__main__":unittest.main()
