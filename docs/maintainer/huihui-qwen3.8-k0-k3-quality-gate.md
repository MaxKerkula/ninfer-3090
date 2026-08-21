# Huihui Qwen3.8 K0/K3 quality gate

This gate compares the exact
`huihui-ai/Huihui-Qwen3.8-27B-abliterated` NInfer artifact on the RTX 3090.
It keeps vision enabled and changes only speculative decoding: K0 disables MTP;
K3 enables MTP with three draft tokens, the optimized LM-head draft path, and
four-token context-lookup verification.

## Accepted result (2026-08-21)

| Suite | Samples | K0 score | K3 score | K0 latency | K3 latency | K0 output tok/s | K3 output tok/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AIME 2025 | 2 | 0.50 | 0.50 | 268.282 s | 146.635 s | 31.71 | 58.79 |
| AIME 2026 | 2 | 1.00 | 1.00 | 82.606 s | 30.480 s | 31.19 | 60.56 |
| GPQA Diamond | 2 | 1.00 | 1.00 | 209.512 s | 82.964 s | 32.00 | 57.46 |
| BFCL v4 smoke | 10 top-level | 1.00 | 1.00 | 4.567 s | 2.299 s | 28.11 | 52.57 |

The small deterministic non-thinking sweep independently measured 31.4118
decode tok/s at K0 and 67.2460 at K3 (2.14x). Three of four responses were
byte-identical. The fourth was semantically comparable but used different
wording, so speculative decoding is not claimed to be bit-exact.

BFCL covered two examples from each of `simple_python`, `multiple`, `parallel`,
`irrelevance`, and `multi_turn_base`. Both runs scored every selected subset at
1.0. EvalScope expanded the multi-turn samples into 50 requests for K0 and 62
for K3, so compare its normalized score and per-request performance, not total
wall time. EvalScope also printed recoverable decode warnings during multi-turn
simulation; the completed normalized reports still scored all selected subsets
at 1.0.

## Reproduction

Install the pinned isolated evaluator from `eval/requirements.txt`, then run the
same suite once with each checked-in configuration:

```powershell
$env:PYTHONPATH = "$PWD\eval"
eval\.venv\Scripts\python.exe -m ninfer_eval run --config eval\configs\huihui-quality-k0.yaml --suite scored_smoke
eval\.venv\Scripts\python.exe -m ninfer_eval run --config eval\configs\huihui-quality-k3.yaml --suite scored_smoke
```

In a separate terminal, start K0 with:

```powershell
build-huihui-sm86-vcpkg\apps\ninfer-serve.exe C:\Users\MaxKe\ninfer-3090\models\huihui_qwen3_8_27b_abliterated.ninfer --host 127.0.0.1 --port 18080 --max-context 65536 --kv-capacity 65536 --max-concurrency 1 --max-pending-requests 16 --prefill-chunk 1024 --kv-dtype rk8v4 --vision --no-cuda-graph --request-log-jsonl eval\runs\huihui-k0.requests.jsonl
```

For K3, append the accepted speculative flags while keeping every other setting
unchanged:

```powershell
build-huihui-sm86-vcpkg\apps\ninfer-serve.exe C:\Users\MaxKe\ninfer-3090\models\huihui_qwen3_8_27b_abliterated.ninfer --host 127.0.0.1 --port 18080 --max-context 65536 --kv-capacity 65536 --max-concurrency 1 --max-pending-requests 16 --prefill-chunk 1024 --kv-dtype rk8v4 --spec mtp --draft-tokens 3 --lm-head-draft --context-lookup --context-lookup-verify-tokens 4 --vision --no-cuda-graph --request-log-jsonl eval\runs\huihui-k3.requests.jsonl
```

The accepted local evidence directories were:

- K0: `eval/runs/huihui-k0/20260821T205157Z-f196e20e`
- K3: `eval/runs/huihui-k3/20260821T211604Z-a70af705`

These run directories and request logs are intentionally ignored because they
can contain model outputs. The YAML configurations and this evidence digest are
the durable provenance.
