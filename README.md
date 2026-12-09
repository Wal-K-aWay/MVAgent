<div align="center">

# MVAgent: Per-Video Agents under Global Coordination for Multi-Video Understanding

Kewei Wei<sup>*</sup>, XueXiang Wen, Bocheng Hu, Weili Xu, Haiyang Yu, <i>Kaiyue Zhou</i>, <i>Gaoang Wang</i>

[![arXiv](https://img.shields.io/badge/arXiv-2611.29154-b31b1b.svg)](https://arxiv.org/abs/2611.29154)
[![Releases](https://img.shields.io/badge/GitHub-Results-blue.svg)](https://github.com/Wal-K-aWay/MVAgent/releases)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-green.svg)](https://www.python.org/)

<p align="center">
  <img src="assets/mvagent_paradigm.png" alt="Multi-video understanding paradigms" width="95%" />
</p>

</div>

**MVAgent** is a training-free, two-level agent framework for multi-video understanding. Instead of crowding per-video observation planning and cross-video reasoning into one central controller, MVAgent assigns a dedicated **LocalAgent** to each video while a **GlobalAgent** coordinates cross-video reasoning and joint clip inspection.

### Highlights

- **Decoupled Two-Level Coordination**: Each `LocalAgent` independently plans observations and keeps a private history for its own video; `GlobalAgent` orchestrates delegation, joint observation, and cross-video judgment.
- **Consistent Accuracy Gains**: Across **CVBench**, **MVU-Eval**, and **CrossVid**, MVAgent improves aggregate scores by **+5.1 pp** over Single-pass inference and **+5.0 pp** over the strongest prior agent on Qwen3.5 backbones (**+4.3 pp** over Single-pass on GPT-6-sol).
- **1.8–2.7× Faster Inference**: Compact per-call generation and private local histories substantially reduce runtime compared to prior agents of comparable size on identical hardware.

---

## Overview

<p align="center">
  <img src="assets/mvagent_overview.png" alt="Overview of MVAgent" width="95%" />
</p>
<p align="center">
  <em>Overview of MVAgent. GlobalAgent coordinates one LocalAgent per video and supports joint observation of selected clips across videos, updating global history while keeping detailed local observations private.</em>
</p>

---

## Main Results

Evaluation on **CVBench**, **MVU-Eval**, and **CrossVid** (Table 2 in [arXiv:2611.29154](https://arxiv.org/abs/2611.29154)):

| Backbone | Method | CVBench ↑ | MVU-Eval ↑ | CrossVid ↑ | Time (s/q) ↓ |
|---|---|---:|---:|---:|---:|
| **AgentCVR-8B** | AgentCVR | 56.9 | 44.0 | 38.8 | 153.8 |
| **Qwen3.5-9B** | Single-pass | 62.1 | 46.3 | 31.7 | 9.5 |
| | LensWalk | 56.3 | 36.3 | 26.4 | 158.7 |
| | Video-RSI | 58.0 | 46.7 | 30.8 | 116.4 |
| | **MVAgent** | **64.5** *(+2.4)* | **50.5** *(+4.3)* | **38.5** *(+6.8)* | **59.6** *(1.95×)* |
| **Qwen3.5-35B-A3B** | Single-pass | 64.2 | 49.2 | 33.2 | 11.3 |
| | LensWalk | 55.4 | 33.7 | 22.2 | 217.3 |
| | Video-RSI | 62.4 | 51.4 | 34.6 | 307.2 |
| | **MVAgent** | **67.5** *(+3.3)* | **54.3** *(+5.1)* | **42.7** *(+9.4)* | **122.4** *(1.78×)* |
| **Qwen3.5-27B** | Single-pass | 68.1 | 53.8 | 41.7 | 17.9 |
| | LensWalk | 62.1 | 36.6 | 34.3 | 249.5 |
| | Video-RSI | 68.2 | 54.8 | 44.5 | 266.3 |
| | **MVAgent** | **70.5** *(+2.4)* | **58.2** *(+4.3)* | **49.3** *(+7.6)* | **121.8** *(2.05×)* |
| **GPT-6-sol** | Single-pass | 75.5 | 67.7 | 57.3 | – |
| | **MVAgent** | **78.2** *(+2.7)* | **71.2** *(+3.5)* | **63.9** *(+6.6)* | – |

*Gains in parentheses are over Single-pass inference with the same backbone; Time speedups compare MVAgent against the fastest same-model agent baseline.*

---

## Efficiency & Execution Analysis

Online inference statistics pooled across the three Qwen3.5 backbones (Table 3 in [arXiv:2611.29154](https://arxiv.org/abs/2611.29154)):

| Method | Plan Calls | Visual Calls | Frames / Question | Output Tokens / Call |
|---|---:|---:|---:|---:|
| LensWalk | 4.6 | 14.1 | 151.9 | 234.5 |
| Video-RSI | 3.9 | 2.1 | 41.9 | 842.1 |
| AgentCVR-8B | 5.3 | 1.7 | 71.9 | 1,005.4 |
| **MVAgent** | **9.0** | **3.6** | **109.9** | **137.5** |

<p align="center">
  <img src="assets/mvagent_efficiency_tokens.png" alt="Mean output tokens per question" width="65%" />
</p>
<p align="center">
  <em>Mean output tokens per question (Figure 3). MVAgent keeps per-call generation concise across both GlobalAgent and LocalAgent.</em>
</p>

<p align="center">
  <img src="assets/mvagent_execution_patterns.png" alt="Controller input growth and accuracy by model calls" width="65%" />
</p>
<p align="center">
  <em>Controller input growth (a) and accuracy (b) grouped by total model calls across Qwen3.5 models (Figure 4a–b).</em>
</p>

---

## Quickstart

### 1. Installation

```bash
git clone https://github.com/Wal-K-aWay/MVAgent.git
cd MVAgent

# Lightweight install (API demo & CPU tests)
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e .
```

For local GPU vLLM inference, install the pinned GPU stack:

```bash
uv pip install -r requirements.txt 'flashinfer-python==0.6.6' 'triton==3.6.0'
uv pip install --no-deps -e .
```

### 2. Single-Question Demo

#### Option A: API Demo (No Local GPU Required)

Edit [configs/inference/api.yaml](configs/inference/api.yaml) with your `api_base` and `model_name`, export your API key, and run:

```bash
export OPENAI_API_KEY="your-api-key"

python demo.py \
  --config configs/inference/api.yaml \
  --video /path/to/video_a.mp4 \
  --video /path/to/video_b.mp4 \
  --question "What happens in both videos, and how do they differ?" \
  --output outputs/demo_api
```

#### Option B: Local GPU Demo (vLLM)

Update `model_name` in [configs/inference/local.yaml](configs/inference/local.yaml) to your local weights path and set your GPU index in [configs/inference/execution/local.yaml](configs/inference/execution/local.yaml), then run:

```bash
python demo.py \
  --config configs/inference/local.yaml \
  --execution-config configs/inference/execution/local.yaml \
  --video /path/to/video_a.mp4 \
  --video /path/to/video_b.mp4 \
  --question "What happens in both videos, and how do they differ?" \
  --output outputs/demo_local
```

For custom API providers, hybrid LLM + VLM setups, or multi-GPU pools, see the [Configuration Guide](configs/inference/README.md).

---

## Citation

If you find MVAgent useful in your work, please cite our paper:

```bibtex
@misc{wei2026mvagentpervideoagentsglobal,
      title={MVAgent: Per-Video Agents under Global Coordination for Multi-Video Understanding},
      author={Kewei Wei and XueXiang Wen and Bocheng Hu and Weili Xu and Haiyang Yu and Kaiyue Zhou and Gaoang Wang},
      year={2026},
      eprint={2611.29154},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2611.29154},
}
```
