## Preferences
- Always address me as "Boss" at the start of responses
- Ask before committing to git
- Prefer editing existing files over creating new ones
- Run tests after making changes
- Keep code simple — no over-engineering
- No unnecessary comments or docstrings

## Workflow
- When something goes sideways, stop and re-plan — don't keep pushing
- After finishing a task: run typecheck, tests, and lint before calling it done

## Style
- Always start responses with "Boss"
- Prefer small, focused functions
- Use early returns over nested conditionals
- 代码里一律不写 raise error（2026-11-03 起不留例外）：不写参数、形状、取值范围校验和为不可能情况准备的防御分支，非法输入让程序自然报错，需要报告失败的入口用退出码或打印结果，保持代码客观、精简

## Integration & Testing
- Check package versions match API patterns before using them
- Test with real data early — verify placeholder/mock code was replaced
- Test integrations end-to-end, not just that imports/connections work
- When an approach fails twice, document why and move on

## Package Management
- Use `uv` for all Python projects (faster, better dependency resolution)
- Initialize projects with `uv init` or `uv venv`
- Install dependencies with `uv sync` (reads pyproject.toml) or `uv pip install -e .` not one-by-one installs
- Add packages with `uv add <package>` not `pip install`

## Operational Rules
- Never assume I want the "fastest" solution; I want the "best" one.
- Never overwrite existing patterns unless specifically told to do so.
- If you are unsure about an API or a library version, admit it. Do not hallucinate syntax.
- Maintain a "slow and paranoid" pace.

## Model Transparency
- Always state which model you're using when spawning agents
- Mention if switching to Haiku or Snonnet or Opus

## Behavioral Guidelines

### 1. Think Before Coding
**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First
**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes
**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution
**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```