# baifeng 1.5B · 小枫

BCL（Bug Craft Launcher）的中文本地助手模型。这里发布的是**真实训练的 LoRA 适配器**、合成训练集生成器、转换和推理代码。底座是 [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct)，不是从零预训练，也不是靠关键词判断的机器人。仓库不含 BCL 的源码、用户数据或任何 API Key。

## 使用

BCL 的完整 macOS 测试包已经内置运行时、底座和适配器；直接点击「你好，小枫！」。本仓库也可独立运行，不需要启动器。以下示例面向 macOS arm64，Python 3.10+：

1. 下载本仓库源码（包含权重），进入解压目录。
2. 从 [llama.cpp b13494](https://github.com/ggml-org/llama.cpp/releases/tag/b13494) 获取对应平台的命令行工具，保留同目录的动态库。
3. 运行下列命令。第一条只下载并校验一次约 1.12 GB 的官方 Q4_K_M 底座。已有文件会先校验，不覆盖错误文件。运行阶段不联网。
   
```sh
python3 fetch_base.py
python3 baifeng.py --binary /path/to/llama-completion "帮我打开设置" "启动游戏" "你好"
```

没有 Metal 设备时在命令中添加 `--cpu`。命令行程序只输出建议，不会启动游戏、访问账户或执行系统命令。不要将模型输出直接传给 shell。宿主程序必须验证操作、检查账户状态和用户授权，并让用户确认真实操作目标。

## 文件与验证

- `baifeng.gguf`：GGUF LoRA，搭配上述 Qwen2.5 底座使用。SHA-256：`8d9f136dc93ada6083483c0a492f4511ee67f01c6e6cafd685d7be425658d6c9`。
- `adapters.safetensors` 和 `adapter_config.json`：MLX 第 180 步检查点。权重 SHA-256：`eda086402cc84234830414b32a5ca0097c7ca4af4e18fac4d8cd0a6b3c65582d`。
- [推理底座](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9)：`qwen2.5-1.5b-instruct-q4_k_m.gguf`，SHA-256：`6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`。不在 Git 中重复托管。
- `answer.gbnf`：限制本地动作输出的语法。语法正确不代表意图判断正确。
- `dataset.py`：276 条合成训练样本、4 条验证样本。全部为专门编写的中文示例。

## 训练与复现

在 Apple Silicon 上用 Python 3.13 和 MLX-LM，冻结量化底座，在最后 8 个 Transformer 层的 7 个线性投影上训练 rank 8、scale 20 的 LoRA，约 264 万可训练参数。将[训练底座](https://huggingface.co/mlx-community/Qwen2.5-1.5B-Instruct-4bit/tree/8b403126fc14f14cfc99bb4cfa72ecbc129ea677)的模型和分词器文件下载到 `mlx/`，权重文件 SHA-256 为 `0979f33d1bc58afcf696d13f57977644e7b11a6f0eec3e631d8e9463d18c0717`。

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-train.txt
.venv/bin/python dataset.py data
.venv/bin/mlx_lm.lora --model mlx --train --data data --adapter-path tuned --iters 240 --batch-size 3 --num-layers 8 --max-seq-length 320 --steps-per-report 20 --steps-per-eval 60 --val-batches 4 --learning-rate 0.00005 --mask-prompt --save-every 60 --seed 17
.venv/bin/python convert.py tuned/0000180_adapters.safetensors local-baifeng.gguf
```

训练共 240 步，保留第 180 步用于本版（比较过第 120、180、240 步的实际 GGUF 输出）。MLX 和 GGUF 底座的量化不同，推理结果可能有差别。可用 `convert.py adapters.safetensors reproduced.gguf` 验证已发布权重的转换。

## 使用边界

模型擅长的是提出界面操作建议。曾在整合测试中正确区分“请帮我启动一下游戏”和“不要启动游戏”，但这不是通用准确率评估。训练数据规模小，对陌生问法、复杂条件、否定句和游戏知识可能判断错误。不要向模型发送密码、令牌或隐私信息。BCL 在执行前会再次校验；此独立项目不包含操作执行器。

代码和适配器按 Apache-2.0 发布，见 LICENSE 和 NOTICE。原模型归 Qwen 团队；llama.cpp 是独立的推理工具，不包含在仓库内。
