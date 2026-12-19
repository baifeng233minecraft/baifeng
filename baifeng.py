"""Run the local assistant with llama-completion (no server and no action execution)."""
import argparse
import json
from pathlib import Path
import subprocess

from dataset import SYSTEM

def infer(binary, base, adapter, question, cpu=False):
    prompt = (f"<|im_start|>system\n{SYSTEM}<|im_end|>\n<|im_start|>user\n"
              + question.replace("<|", "＜|") + "<|im_end|>\n<|im_start|>assistant\n")
    args = [binary, "-m", base, "--lora", adapter, "--no-warmup",
            "--no-display-prompt", "--no-conversation", "--no-escape",
            "--no-perf", "--temp", "0", "-c", "4096", "-n", "256",
            "--grammar-file", str(Path(__file__).with_name("answer.gbnf")),
            "-f", "/dev/stdin"]
    if cpu:
        args += ["--device", "none", "-ngl", "0"]
    result = subprocess.run(args, input=prompt + "\n", text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise RuntimeError(result.stderr[-350:])
    return json.loads(result.stdout.strip().removesuffix("[end of text]").strip())

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="+")
    parser.add_argument("--binary", default="llama-completion")
    parser.add_argument("--base", default="base.gguf")
    parser.add_argument("--adapter", default="baifeng.gguf")
    parser.add_argument("--cpu", action="store_true")
    args = parser.parse_args()
    for q in args.question:
        print(q, infer(args.binary, args.base, args.adapter, q, args.cpu), flush=True)
