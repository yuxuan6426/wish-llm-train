"""Load and test any released checkpoint (InkStone 135K MiniGPT .pt or Moark Qwen2.5 LoRA adapter.tar.gz).

Examples:
  # 1) Sample from a from-scratch 135K MiniGPT checkpoint (CPU, <1s)
  python scripts/try_weights.py minigpt --ckpt ink-shishuo-minigpt-135k.pt --prompt "王丞相"

  # 2) Compare Base Qwen2.5 vs LoRA adapter on a custom prompt
  python scripts/try_weights.py lora --base Qwen/Qwen2.5-1.5B-Instruct --adapter qwen25-1.5b-shishuo-lora.tar.gz \
      --prompt "请将下面这句话改写为《世说新语》风格的文言文：\n当时有人从长安来，元帝问起洛阳的情况，听完后不自觉地伤心流泪。"
"""
from __future__ import annotations

import argparse
import tarfile
import tempfile
from pathlib import Path

import torch


def run_minigpt(ckpt_path: Path, prompt: str, max_new_tokens: int, temperature: float) -> None:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "runners"))
    from inkstone_minigpt_pretrain import MiniGPT

    blob = torch.load(str(ckpt_path), map_location="cpu", weights_only=False)
    stoi: dict[str, int] = blob["stoi"]
    itos = {i: ch for ch, i in stoi.items()}
    cfg = blob["config"]
    model = MiniGPT(
        vocab_size=len(stoi),
        block_size=int(cfg.get("block_size", 32)),
        d_model=int(cfg.get("d_model", 64)),
        n_head=int(cfg.get("n_head", 4)),
        n_layer=int(cfg.get("n_layer", 2)),
    )
    model.load_state_dict(blob["model_state"])
    model.eval()

    ids = [stoi.get(c, 0) for c in prompt] or [1]
    torch.manual_seed(42)
    out = model.generate(torch.tensor([ids], dtype=torch.long), max_new_tokens=max_new_tokens, temperature=temperature, top_k=20)
    text = "".join(itos[i] for i in out[0].tolist() if i != 0)
    print(f"[MiniGPT] checkpoint={ckpt_path.name}")
    print(text)


def run_lora(base_model: str, adapter_path: Path, prompt: str, system: str, max_new_tokens: int) -> None:
    from modelscope import snapshot_download
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.bfloat16 if (device == "cuda" and torch.cuda.is_bf16_supported()) else (torch.float16 if device == "cuda" else torch.float32)

    model_dir = snapshot_download(base_model)
    tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(model_dir, dtype=dtype, trust_remote_code=True).to(device)

    msgs = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(text, return_tensors="pt").to(device)

    def infer(m) -> str:
        m.eval()
        with torch.no_grad():
            gen = m.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=tokenizer.eos_token_id)
        return tokenizer.decode(gen[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()

    print("=== 微调前 (Base) ===")
    print(infer(model))

    with tempfile.TemporaryDirectory() as td:
        if adapter_path.is_dir():
            ad_dir = adapter_path
        else:
            with tarfile.open(adapter_path, "r:gz") as tar:
                tar.extractall(td)
            ad_dir = Path(td) / "adapter"
            if not (ad_dir / "adapter_config.json").exists():
                ad_dir = Path(td)
        peft_model = PeftModel.from_pretrained(model, str(ad_dir)).to(device)
        print("\n=== 微调后 (LoRA) ===")
        print(infer(peft_model))


def main() -> None:
    p = argparse.ArgumentParser(description="Try released MiniGPT or Qwen2.5 LoRA weights")
    sub = p.add_subparsers(dest="mode", required=True)

    p1 = sub.add_parser("minigpt")
    p1.add_argument("--ckpt", type=Path, required=True)
    p1.add_argument("--prompt", default="王丞相")
    p1.add_argument("--max-new-tokens", type=int, default=60)
    p1.add_argument("--temperature", type=float, default=0.8)

    p2 = sub.add_parser("lora")
    p2.add_argument("--base", default="Qwen/Qwen2.5-1.5B-Instruct")
    p2.add_argument("--adapter", type=Path, required=True)
    p2.add_argument("--system", default="你是一位熟读《世说新语》的魏晋文人，擅长将现代白话精准改写为简雅清峻的魏晋文言。请只输出改写后的文言文，不附加解释。")
    p2.add_argument("--prompt", required=True)
    p2.add_argument("--max-new-tokens", type=int, default=160)

    a = p.parse_args()
    if a.mode == "minigpt":
        run_minigpt(a.ckpt, a.prompt, a.max_new_tokens, a.temperature)
    else:
        run_lora(a.base, a.adapter, a.prompt, a.system, a.max_new_tokens)


if __name__ == "__main__":
    main()
