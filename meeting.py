"""One span, one prediction. The targets are held outside the input builder."""
import time
import torch
from torch import nn
from sklearn.metrics import classification_report
from safetensors.torch import save_file,load_file
from core import A,OUT,source,read,rows,save,sha,authorize,write_rows
from encoder import Bert

LABELS = [x["name"] for x in sorted(read(source("data/meetings/label_schema.json"))["labels"],key=lambda x:x["id"])]
SEED = 42

def examples(split, private_only=False):
    for meeting in rows("meetings/"+split):
        if private_only and meeting["source_file"]!="data/meetings/client_a_meeting.txt":
            continue
        data = source(meeting["source_file"]).read_bytes()
        if sha(data)!=meeting["source_sha256"] or meeting["split"]!=split:
            raise ValueError("Wrong meeting or split")
        transcript = data.decode("utf-8")
        for span in meeting["spans"]:
            a,b = span["offset_start"],span["offset_end"]
            if transcript[a:b]!=span["text"]:
                raise ValueError("Broken transcript offset")
            fields = {k:span[k] for k in ("span_id","turn_id","speaker","offset_start","offset_end","text")}
            yield dict(fields,meeting=meeting["meeting_id"],left=transcript[max(0,a-240):a],
                       right=transcript[b:b+240]), LABELS.index(span["label"])

class Roles(nn.Module):
    def __init__(self):
        super().__init__()
        self.bert = Bert("tiny")
        self.head = nn.Sequential(nn.Dropout(0.2),nn.Linear(self.bert.size,12))

    def batch(self,items):
        tokens = self.bert.tokens
        seq,segments = [],[]
        for x in items:
            target = [101]+tokens(x["text"])[:64]+[102]
            context = tokens(x["left"])[-13:]+[102]+tokens(x["right"])[:13]+[102]
            seq.append(torch.tensor(target+context))
            segments.append(torch.tensor([0]*len(target)+[1]*len(context)))
        return tuple(nn.utils.rnn.pad_sequence(arr,batch_first=True) for arr in (seq,segments))

    def forward(self,ids,types):
        hidden = self.bert(ids,types)
        target = ((types==0)&(ids>102)).unsqueeze(-1)
        return self.head((hidden*target).sum(1)/target.sum(1).clamp(min=1))

@torch.inference_mode()
def predict(model, batch):
    model.eval()
    ids,types = batch
    logits = torch.cat([model(x,y) for x,y in zip(ids.split(64),types.split(64))])
    return logits.argmax(1).tolist()

def report(gold,pred):
    r = classification_report(gold,pred,labels=list(range(12)),target_names=LABELS,output_dict=True,zero_division=0)
    return {"macro_f1":r["macro avg"]["f1-score"],"per_class":{k:r[k] for k in LABELS}}

def train():
    torch.manual_seed(SEED)
    start = time.perf_counter()
    model = Roles()
    save_file(model.state_dict(),str(OUT/"initial.safetensors"))
    def dataset(split):
        items,labels = zip(*examples(split))
        return model.batch(items), torch.tensor(labels)
    (ids,types),gold = dataset("train")
    dev,labels = dataset("dev")
    optimizer = torch.optim.AdamW([{"params":model.bert.parameters(),"lr":0.0001},
                                   {"params":model.head.parameters(),"lr":0.001}],weight_decay=0.01)
    loss_fn = nn.CrossEntropyLoss(weight=gold.bincount().float().rsqrt())
    log,best = [],-1
    for epoch in range(1,10):
        model.train()
        loss_sum = 0
        for idx in torch.randperm(len(ids)).split(48):
            optimizer.zero_grad()
            loss = loss_fn(model(ids[idx],types[idx]),gold[idx])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(),1.)
            optimizer.step()
            loss_sum += loss.item()*len(idx)
        score = report(labels.tolist(),predict(model,dev))["macro_f1"]
        log.append(dict(epoch=epoch,loss=loss_sum/len(ids),dev_macro_f1=score,seconds=time.perf_counter()-start))
        if score>best:
            best = score
            save_file(model.state_dict(),str(OUT/"roles.safetensors"))
        print(log[-1],flush=True)
        save(OUT/"training.json",log)

    items,actual = zip(*examples("public_eval"))
    inputs = model.batch(items)
    scores = {}
    predictions = []
    for name in ("initial","roles"):
        model.load_state_dict(load_file(str(OUT/(name+".safetensors"))))
        pred = predict(model,inputs)
        scores[name]=report(actual,pred)
        for item,g,p in zip(items,actual,pred):
            predictions.append(dict(model=name,meeting=item["meeting"],span=item["span_id"],
                                    gold=LABELS[g],prediction=LABELS[p]))
    save(OUT/"meeting_scores.json",scores)
    write_rows(OUT/"predictions.jsonl",predictions)
    print({k:v["macro_f1"] for k,v in scores.items()})

def infer(matter):
    authorize(matter,A)
    model=Roles()
    model.load_state_dict(load_file(str(OUT/"roles.safetensors")))
    items=[x for x,_ in examples("public_eval",True)]
    preds=predict(model,model.batch(items))
    return [dict(x,role=LABELS[y]) for x,y in zip(items,preds)]

if __name__=="__main__":
    train()
