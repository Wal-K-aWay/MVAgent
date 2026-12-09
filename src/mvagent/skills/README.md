# Runtime Skills

Each agent (`GlobalAgent` and `LocalAgent`) supports a single fixed plain-text / Markdown
Skill prompt that is loaded once by `MVAgentEngine` and injected persistently into the
`## Decision strategy` section on every planning decision.

## Configuration

```yaml
agents:
  global_agent:
    skill:
      enabled: true
      path: path/to/global_skill.md
  local_agent:
    skill:
      enabled: true
      path: path/to/local_skill.md
```

Set `enabled: false` to disable a role's Skill prompt.

## Modules

- `loader.py`: `load_skill(path)` resolves and loads one non-empty UTF-8 Skill file.
- `prompts.py`: `render_skill_text(text)` rebases Markdown headings to `H3` or deeper and rejects unclosed code fences so injected text cannot break the outer prompt structure.
