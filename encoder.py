"""BERT with packed multi-head attention. Map the published weights explicitly."""
import torch
from torch import nn
from safetensors.torch import load_file
from tokenizers import BertWordPieceTokenizer
from core import ASSETS, read

torch.set_num_threads(5)

class Bert(nn.Module):
    def __init__(self, name):
        super().__init__()
        path = ASSETS / name
        c = read(path/"config.json")
        h = c["hidden_size"]
        self.size = h
        self.tok = BertWordPieceTokenizer(str(path/"vocab.txt"), lowercase=True)
        params = load_file(str(path/"model.safetensors"))
        w = {k.removeprefix("bert.").replace(".gamma",".weight").replace(".beta",".bias"):v for k,v in params.items()}
        self.word, self.pos, self.segment = [
            nn.Embedding.from_pretrained(w["embeddings."+key+"_embeddings.weight"],freeze=False)
            for key in ("word","position","token_type")]
        eps = c.get("layer_norm_eps",1e-12)
        self.norm = nn.LayerNorm(h, eps=eps)
        self.norm.load_state_dict({k:w["embeddings.LayerNorm."+k] for k in ("weight","bias")})
        self.drop = nn.Dropout(0.1)
        self.blocks = nn.ModuleList()
        for idx in range(c["num_hidden_layers"]):
            layer = nn.TransformerEncoderLayer(h,c["num_attention_heads"],c["intermediate_size"],
                                                activation="gelu",batch_first=True,layer_norm_eps=eps)
            # BERT applies dropout after the feed-forward projection only.
            layer.dropout.p = 0.
            prefix = f"encoder.layer.{idx}."
            mapping = {"self_attn.out_proj":"attention.output.dense","norm1":"attention.output.LayerNorm",
                       "linear1":"intermediate.dense","linear2":"output.dense","norm2":"output.LayerNorm"}
            state = {}
            for suffix in ("weight","bias"):
                state["self_attn.in_proj_"+suffix] = torch.cat([
                    w[prefix+"attention.self."+key+"."+suffix] for key in ("query","key","value")])
                for dest,src in mapping.items():
                    state[dest+"."+suffix] = w[prefix+src+"."+suffix]
            layer.load_state_dict(state,strict=True)
            self.blocks.append(layer)

    def tokens(self,text):
        return self.tok.encode(text,add_special_tokens=False).ids

    def forward(self,ids,types=None):
        pos = torch.arange(ids.shape[1], device=ids.device)
        if types is None:
            types = torch.zeros_like(ids)
        x = self.drop(self.norm(self.word(ids)+self.pos(pos)+self.segment(types)))
        for layer in self.blocks:
            x = layer(x,src_key_padding_mask=ids.eq(0))
        return x

    @torch.inference_mode()
    def embed(self,texts):
        self.eval()
        seq = [torch.tensor([101]+self.tokens(t)[:254]+[102]) for t in texts]
        ids = nn.utils.rnn.pad_sequence(seq,batch_first=True)
        mask = ids.ne(0).unsqueeze(-1)
        return ((self(ids)*mask).sum(1)/mask.sum(1)).numpy()
