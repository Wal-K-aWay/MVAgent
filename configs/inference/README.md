# Configuration Guide

| File | Purpose |
|---|---|
| [`api.yaml`](api.yaml) | Multimodal API config (`api_vlm`, no GPU needed) |
| [`local.yaml`](local.yaml) | Local vLLM config (`local_vllm`, Qwen3.5 9B / 27B / 35B-A3B) |
| [`execution/local.yaml`](execution/local.yaml) | Local GPU replica pool paired with `local.yaml` (`--execution-config`) |

---

## 1. Runtime Config (`--config`)

Every run requires a runtime YAML with three sections: `models`, `runtime`, and `agents`.

```yaml
models:
  vlm_api:
    type: api_vlm                # api_vlm | api_llm | local_vllm
    provider: openai_compatible  # see supported providers below
    api_base: https://api.openai.com/v1
    model_name: gpt-4o
    api_key: OPENAI_API_KEY      # env var name (never hardcode keys)
    temperature: 0.0
    max_tokens: 2048
    max_videos_per_request: 4
    max_video_frames_per_request: 128
    video_mode: video_url

runtime:
  output_dir: outputs
  cache_dir: .cache/mvagent
  video_concurrency: 2           # parallel LocalAgents per question

agents:
  global_agent:
    model: { model_type: vlm_api }     # text-only: api_llm / api_vlm / local_vllm
    max_steps: 5
    max_videos_per_watch: 4
  local_agent:
    planner: { model_type: vlm_api }   # text-only: api_llm / api_vlm / local_vllm
    observer: { model_type: vlm_api }  # visual: must be api_vlm or local_vllm
    max_steps: 5
    max_ranges_per_action: 8
```

### Supported Model Types & Providers

| `type` | `provider` | Notes |
|---|---|---|
| `api_vlm` | `openai_compatible`*, `dashscope`, `bigmodel`, `anthropic_compatible`*, `minimax_anthropic` | Full text + video support; `video_mode` must be `video_url` |
| `api_llm` | `deepseek`, `anthropic_compatible`*, `minimax_anthropic` | Text-only (for `global_agent.model` / `local_agent.planner`); no visual fields |
| `local_vllm` | *(not needed)* | Set `model_name` to local weights path; pair with `--execution-config` |

*\* Requires `api_base`. Always pass an environment variable name in `api_key` (e.g., `OPENAI_API_KEY`).*

### Hybrid Planner + Observer (Optional)

You can mix a text LLM for planning with a VLM for video observation by declaring two entries under `models:` and referencing them separately under `agents.global_agent.model` / `agents.local_agent.planner` vs `agents.local_agent.observer`.

---

## 2. Execution Config (`--execution-config`, Local GPU Only)

Required when using `type: local_vllm`. The key under `model_pools` must match the model name in `--config`. Add more entries under `replicas` with distinct GPU IDs and localhost ports to scale across GPUs:

```yaml
question_workers: auto
max_prepared_requests: auto
question_timeout_sec: 7200
model_pools:
  qwen3_5_9b_local:
    replicas:
      - gpus: [0]
        endpoint: http://127.0.0.1:8100/v1
        max_inflight: 1
      # - gpus: [1]
      #   endpoint: http://127.0.0.1:8101/v1
      #   max_inflight: 1
```

---

## 3. Validate Before Running

```bash
python -c "from mvagent.configs import MVAgentConfig; MVAgentConfig.from_yaml('configs/inference/local.yaml')"
```
