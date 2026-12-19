"""Convert this specific MLX Qwen2 LoRA to a portable llama.cpp adapter."""
import sys
import json
from pathlib import Path

import gguf
import numpy as np
from safetensors.numpy import load_file

names = {"q_proj": "attn_q", "v_proj": "attn_v", "k_proj": "attn_k",
         "o_proj": "attn_output", "gate_proj": "ffn_gate",
         "up_proj": "ffn_up", "down_proj": "ffn_down"}
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
cfg = json.loads((src.parent / "adapter_config.json").read_text())["lora_parameters"]
weights = load_file(str(src))
if len(weights) != 112:
    raise ValueError("Expected the last eight layers with seven LoRA pairs each")
writer = gguf.GGUFWriter(str(dst), "qwen2")
writer.add_type("adapter")
writer.add_name("baifeng 1.5B BCL")
writer.add_string("adapter.type", "lora")
# MLX applies scale * xAB; llama.cpp applies (alpha / rank) * xAB.
writer.add_float32("adapter.lora.alpha", float(cfg["scale"] * cfg["rank"]))
for key, value in sorted(weights.items()):
    root, layers, index, submodule, name, direction = key.split(".")
    assert root == "model" and layers == "layers" and 20 <= int(index) <= 27
    assert direction in {"lora_a", "lora_b"} and np.isfinite(value).all()
    assert value.shape[1 if direction == "lora_a" else 0] == cfg["rank"]
    writer.add_tensor(f"blk.{index}.{names[name]}.weight.{direction}",
                      np.ascontiguousarray(value.T, dtype=np.float16))
writer.write_header_to_file()
writer.write_kv_data_to_file()
writer.write_tensors_to_file()
writer.close()
