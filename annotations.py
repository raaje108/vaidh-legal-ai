"""Reading notes. Each list is one positive followed by four checked distractors.
Indices for long paragraphs expand to nearby sentence boundaries before export.
"""
import re
from core import ROOT, corpus, rows, write_rows

BOOK = [
("sc-12cb93e0f0bcbd28", [
("Can a corporation ratify an officer's signature on pleadings by implication?",[
(7912,8350,"Explains express and implied ratification, including conduct at trial."),
(5000,5250,"Lower court found no proof of initial authority. It does not explain subsequent approval."),
(2624,2864,"Signing loan documents concerns borrowing, not corporate pleadings."),
(2866,3006,"Guarantee liability is a separate framed issue."),
(10699,11551,"Disposition on issue one does not explain modes of ratification.")]),
("What additional evidence could appellate courts order to verify Rohatgi's authority under Order 41?",[
(8750,9210,"Identifies the power of attorney or examination of a witness."),
(5000,5250,"Identifies the evidentiary defect, without the appellate remedy."),
(3180,3272,"Admissibility of a bank account statement is a different evidence question."),
(2624,2864,"Documents proving a loan do not prove power to institute suit."),
(10699,11551,"The eventual decree gives no directions about additional proof.")])]),
("sc-73f8e5040cbd8f39",[
("What pendente lite and future interest rate did the Supreme Court finally direct in this appeal?",[
(8144,8445,"Operative direction sets the new nine percent rate."),
(2232,2742,"Earlier tribunal rates were challenged and are not the final order."),
(2744,3196,"Counsel criticises the earlier rates, without giving the final ruling."),
(3198,3521,"Respondent defends the earlier rate."),
(5137,5417,"Explains a silent decree, not the specific award.")]),
("How should a court exercise discretion when fixing a reasonable rate of interest under Section 34?",[
(5419,6177,"Explains reasonable judicial discretion and its limits."),
(4949,5135,"Defines a commercial transaction only."),
(5137,5417,"Deals with absence of an interest direction, not selecting the rate."),
(2232,2742,"Recites the tribunal's numbers without discretion principles."),
(3198,3521,"A party's justification for default is not the judicial standard.")])]),
("sc-3d1c9536d8a3cea7",[
("How should the insurer adjust a partial payment already made toward the award for the vessel?",[
(6613,7301,"Explicitly instructs adjustment of prior payments and payment of the remainder."),
(7890,8212,"Similar six-week period relates to costs, not credit for past payment."),
(588,791,"Payments here concern premiums."),
(2876,3235,"An earlier settlement figure does not explain credit against the award."),
(6127,6611,"Supports liability based on valuation without addressing partial payment.")]),
("What value did the insurer's surveyor assign to the vessel before the loss?",[
(793,1397,"Records the surveyor's inspection and original valuation."),
(3604,3912,"The insurer later disputes the valuation and gives its own lower figure."),
(2876,3235,"Post-loss investigation and settlement are different events."),
(1758,2010,"The general valued-policy provision supplies no case-specific number."),
(7890,8212,"The rupee figure is litigation costs.")])]),
("sc-354d1a8b8e2589ce",[
("Which three High Courts were identified together as supporting the appellant on rateable distribution?",[
(3850,4270,"Explicitly groups Madras, Calcutta and Bombay."),
(9320,9790,"The task of accounts officials supplies no list of courts."),
(10390,10960,"Determines late priority in this case without naming the three authorities."),
(10980,11380,"Identifies the reversed order rather than three supporting High Courts."),
(8650,9040,"Explains when claims crystallise without identifying the three courts.")]),
("Can accounts and cash officials refuse payment after the distribution order, and why?",[
(9240,9890,"Applies the refusal test and explains the officials must implement the order."),
(3850,4270,"Identifies earlier High Courts and ownership, without the officials' duties."),
(10980,11380,"Appeal disposition addresses the remedy rather than administrative duties."),
(10390,10960,"Concerns a late State claim, not officials refusing disbursement."),
(6360,6730,"Discussion of precedent and attachment does not apply the refusal test.")])]),
("sc-80c1d776f0a6abcd",[
("Who had to bear the flyover load test expense under the High Court directions and what time was allowed?",[
(9100,9670,"Directions ii and iii specify the petitioner and three-month window."),
(7120,7350,"Explains the purpose of testing but gives no cost allocation."),
(2910,3400,"Committee remarks on a missing test in the IIT report, without court directions."),
(5340,5840,"Government recommendations concern project work, not test costs."),
(10100,10520,"Review of arbitrariness does not set a testing budget or deadline.")]),
("Why was acceptance of the expert committee report by Kerala held difficult to characterise as arbitrary?",[
(10080,10520,"Judicial assessment relies on the five experts resolving divergent views."),
(9100,9670,"The lower court's test directions do not explain appellate review."),
(7100,7360,"Counsel advocates testing, without the later review finding."),
(6450,7010,"Cracks and tender materials describe the underlying technical dispute."),
(5310,5850,"Implements a recommendation without assessing arbitrariness.")])]),
("sc-1b274f17b9d58518",[
("When may the executing court entertain an extension of time and how must it treat the application?",[
(16410,16640,"Requires the same trial and executing court and treatment as filed in the main suit."),
(954,1360,"Original directions set a deposit date without identifying the competent forum."),
(2730,3030,"Filing history does not give the jurisdictional test."),
(10900,11210,"Concerns performance timing rather than the competent forum."),
(19760,20140,"Refusal on equitable grounds is distinct from jurisdiction.")]),
("Why did the decree holders' failure to pay the balance weigh against a discretionary time extension in this case?",[
(19360,20130,"The final reasoning identifies lack of explanation or vendor fault and refuses relief."),
(16410,16640,"Power to hear an application does not resolve the merits."),
(954,1360,"The original deposit deadline does not explain the eventual refusal."),
(14900,15510,"Discusses a transferee court's jurisdiction."),
(5360,5700,"Statutory text identifies a vendor remedy rather than the factual reasons here.")])])
]

def generate():
    result=[]
    for i,(key,questions) in enumerate(BOOK):
        doc=corpus()[key]
        text=doc["text"]
        boundaries=[0]+[m.end() for m in re.finditer(r"(?<=[.?!])\s+(?=[A-Z(“])",text)]+[len(text)]
        for j,(q,pairs) in enumerate(questions):
            for k,(a,b,why) in enumerate(pairs):
                if key=="sc-80c1d776f0a6abcd" and a>=9100:
                    a,b = ((9093,text.index("8) Having")) if a==9100 else
                           (text.index("9) Given"),text.index("10) The appeals")))
                elif key=="sc-80c1d776f0a6abcd" and a==7100:
                    a,b=text.index("7) After considering"),text.index("“19.")
                elif key=="sc-80c1d776f0a6abcd" and a==6450:
                    a,b=6270,text.index("7) After considering")
                elif text[a-1:a]!="\n" or text[b:b+1]!="\n":
                    a=max(x for x in boundaries if x<=a)
                    b=min(x for x in boundaries if x>=b)
                while text[b-1].isspace(): b-=1
                result.append(dict(question_id=f"T{2*i+j+1:02}",question=q,document_id=key,
                    case_family_id=doc["case_family_id"],partition="fit" if i<4 else "validate",
                    offset_start=a,offset_end=b,passage=text[a:b],label=int(k==0),reason=why))
    # Sort by source position, never put positives first as a tie-breaking shortcut.
    result.sort(key=lambda r:(r["question_id"],r["offset_start"]))
    write_rows(ROOT/"pairs.jsonl",[dict(row=i,**r) for i,r in enumerate(result,1)])

if __name__=="__main__":
    generate()
