# Create Prompt: Next-Step Scenarios

> Reference for `commands/create-prompt.md`, moved verbatim so the main body stays under Antigravity's 24000-byte skill limit. Read it after saving prompts, before presenting the decision tree.

<single_prompt_scenario>
If you created ONE prompt (e.g., `./prompts/005-implement-feature.md`):

<presentation>
Saved prompt to ./prompts/005-implement-feature.md

What's next?

If `DEFAULT_RUN_OPTS` is set:
1. Run with your defaults ({DEFAULT_RUN_OPTS})
2. Run prompt now
3. Review/edit prompt first
4. Save for later
5. Other

Choose (1-5): _

If `DEFAULT_RUN_OPTS` is not set:
1. Run prompt now
2. Review/edit prompt first
3. Save for later
4. Other

Choose (1-4): _
</presentation>

<action>
If user chooses "Run with your defaults", append `DEFAULT_RUN_OPTS` verbatim to `/daplug:run-prompt 005` and execute it.

If user chooses "Run prompt now", run `npx cclimits --json 2>/dev/null`, summarize current quota status, then present this model menu:

<!-- BEGIN GENERATED: create-prompt-selection-menu -->
  **Claude:** {usage status}
  1. claude - sub-agent in current context
  2. cc-sonnet - Claude Code CLI Sonnet 5.5
  3. cc-opus - floating Opus alias, currently Opus 5.5
  4. opus56 - Claude Code CLI Opus 5.6
  5. sonnet56 - Claude Code CLI Sonnet 5.6
  6. fable - floating Fable alias, currently Fable 5.2
  7. fable52 - Fable 5.2 explicit pin, 1M context
  8. fable51 - Fable 5.1 explicit pin, 1M context

  **Codex (OpenAI):** {usage status}
  9. codex - {X}% used - gpt-5.6-terra standard
  10. codex-spark - {X}% used - fast/low-cost coding tier
  11. codex-high - {X}% used - higher reasoning
  12. codex-xhigh - {X}% used - maximum reasoning
  13. sol - {X}% used - gpt-6.2-sol frontier tier
  14. terra - {X}% used - gpt-5.6-terra balanced tier
  15. luna - {X}% used - gpt-6-luna fast/affordable tier
  16. astra - {X}% used - gpt-6.3-astra explicit shorthand
  17. gpt54 - {X}% used - gpt-5.4 explicit shorthand
  18. gpt54-high - {X}% used - deep reasoning
  19. gpt54-xhigh - {X}% used - maximum reasoning
  20. gpt55 - {X}% used - gpt-5.5 explicit shorthand
  21. gpt55-high - {X}% used - deep reasoning
  22. gpt55-xhigh - {X}% used - maximum reasoning
  23. gpt52 - {X}% used - planning, research, analysis
  24. gpt52-high - {X}% used - deep reasoning
  25. gpt52-xhigh - {X}% used - maximum reasoning (30+ min tasks)

  **Gemini (Google):** {show each model's usage}
  26. gemini - {X}% used - 3.8-flash High via Antigravity, default Gemini shorthand
  27. gemini-high - {X}% used - 2.5-pro
  28. gemini-xhigh - {X}% used - 3-pro preview
  29. gemini25pro - {X}% used - 2.5-pro, stable/capable
  30. gemini25flash - {X}% used - 2.5-flash, fast/cost-effective
  31. gemini25lite - {X}% used - 2.5-flash-lite, fastest
  32. gemini3flash - {X}% used - 3-flash explicit
  33. gemini3pro - {X}% used - 3-pro, most capable
  34. gemini31pro - {X}% used - 3.1 Pro Preview if available
  35. gemini37 - {X}% used - 3.8-flash High, default 3.7 Flash alias
  36. gemini37-high - {X}% used - 3.8-flash High, latest deep reasoning
  37. gemini37-medium - {X}% used - 3.8-flash Medium, latest balanced Flash
  38. gemini37-low - {X}% used - 3.8-flash Low, latest fast tier
  39. argon - {X}% used - Argon High, AGY only
  40. argon-high - {X}% used - Argon High, AGY only
  41. argon-medium - {X}% used - Argon Medium, AGY only
  42. argon-low - {X}% used - Argon Low, AGY only
  43. carbon - {X}% used - Carbon High, AGY only
  44. carbon-high - {X}% used - Carbon High, AGY only
  45. carbon-medium - {X}% used - Carbon Medium, AGY only
  46. carbon-low - {X}% used - Carbon Low, AGY only
  47. hydrogen - {X}% used - Hydrogen High, AGY only
  48. hydrogen-xhigh - {X}% used - Hydrogen XHigh, AGY only
  49. hydrogen-high - {X}% used - Hydrogen High, AGY only
  50. hydrogen-medium - {X}% used - Hydrogen Medium, AGY only
  51. hydrogen-low - {X}% used - Hydrogen Low, AGY only
  52. neon - {X}% used - Neon High, AGY only
  53. neon-xhigh - {X}% used - Neon XHigh, AGY only
  54. neon-high - {X}% used - Neon High, AGY only
  55. neon-medium - {X}% used - Neon Medium, AGY only
  56. neon-low - {X}% used - Neon Low, AGY only
  57. agy - {X}% used - 3.8-flash High, default agy shorthand

  **Z.AI / OpenCode:** {usage status}
  58. zai - {X}% used - Z.AI GLM-4.7
  59. glm5 - {X}% used - Z.AI GLM-5.3 latest alias
  60. glm52 - {X}% used - Z.AI GLM-5.2 explicit pin
  61. glm53 - {X}% used - Z.AI GLM-5.3 explicit pin
  62. flash - {X}% used - Z.AI GLM-5.3-Flash multimodal, 3x quota, reasoning max
  63. glm53-flash - {X}% used - Z.AI GLM-5.3-Flash versioned alias of flash
  64. kimi - {X}% used - Kimi K2.5 via OpenCode
  65. opencode - {X}% used - OpenCode GLM-4.7

  **Synthetic:** {requests}/{limit} requests
  66. synthetic - Synthetic floating (currently DS V4.1 Flash)
  67. syn-flash - Synthetic floating (currently GLM-4.7-Flash)
  68. syn-kimi - Synthetic floating (currently Kimi-K3.1-Pro) vision
  69. syn-qwen - Synthetic floating (currently Inkling-2-Mini) vision
  70. syn-qwen38 - Synthetic Qwen3.8-27B vision
  71. syn-inkling - Synthetic Inkling-2-Mini vision
  72. synthetic-fast - Fast (2× quota)
  73. syn-flash-fast - Fast (2× quota)
  74. syn-kimi-fast - Fast (2× quota)
  75. syn-qwen-fast - Fast (2× quota)
  76. syn-qwen38-fast - Fast (2× quota)
  77. syn-inkling-fast - Fast (2× quota)
  78. syn-large-text - Floating
  79. syn-small-text - Floating
  80. syn-large-vision - Floating
  81. syn-small-vision - Floating
  82. syn-large-text-fast - Floating, 2× quota
  83. syn-small-text-fast - Floating, 2× quota
  84. syn-large-vision-fast - Floating, 2× quota
  85. syn-small-vision-fast - Floating, 2× quota
  86. syn-ergo-fast - Fast (2× quota)
  87. syn-glm53-fast - Fast (2× quota)
  88. syn-glm53-flash-fast - Fast (2× quota)
  89. syn-ds41-flash-fast - Fast (2× quota)
  90. syn-ergo - Synthetic Amazon Ergo beta text-only
  91. syn-glm53 - Synthetic GLM-5.3 beta text-only
  92. syn-glm53-flash - Synthetic GLM-5.3-Flash beta vision
  93. syn-ds41-flash - Synthetic DeepSeek V4.1 Flash 1214 vision
  94. deepseek - Synthetic DeepSeek V4.1 Flash 1214 (alias of syn-ds41-flash)

  **Local:** {usage status}
  95. local - local qwen3.6-35b-a3b, no quota
  96. qwen - local qwen3.6-35b-a3b, no quota
  97. devstral - local Devstral, no quota
  98. glm-local - local GLM-4.7 Flash, no quota
  99. qwen-small - local qwen3-4b, no quota
  100. qwen36 - local qwen3.6-35b-a3b, no quota
  101. qwen36-27b - local qwen3.6-27b, no quota

  Choose (1-101), or type model with flags (e.g., 'codex --worktree --loop'): _
<!-- END GENERATED: create-prompt-selection-menu -->

After selection:
- If the user typed model flags, append those flags to `/daplug:run-prompt 005`.
- If the user selected a listed model, run `/daplug:run-prompt 005 --model {selected_model}`.
- If the selected model is `claude`, `--model claude` may be omitted, but keeping it is valid.
- Add `--worktree`, `--loop`, or other flags if the user requested them.
- If the user chose to set defaults, save the exact selected flags string with `python3 "$CONFIG_READER" set default_run_prompt_options "$SELECTED_FLAGS" --scope user` before executing.
</action>
</single_prompt_scenario>

<parallel_scenario>
If you created MULTIPLE prompts that CAN run in parallel (e.g., independent modules, no shared files):

<presentation>
Saved prompts:
- ./prompts/005-implement-auth.md
- ./prompts/006-implement-api.md
- ./prompts/007-implement-ui.md

What's next?

If `DEFAULT_RUN_OPTS` is set:
1. Run all prompts in parallel with your defaults ({DEFAULT_RUN_OPTS})
2. Run all prompts in parallel now
3. Run prompts sequentially instead
4. Review/edit prompts first
5. Save for later

Choose (1-5): _

If `DEFAULT_RUN_OPTS` is not set:
1. Run all prompts in parallel now
2. Run prompts sequentially instead
3. Review/edit prompts first
4. Save for later

Choose (1-4): _
</presentation>

<actions>
If running now, run `npx cclimits --json 2>/dev/null`, summarize current quota status, then present this model menu:

<!-- BEGIN GENERATED: create-prompt-parallel-selection-menu -->
  **Claude:** {usage status}
  1. claude - sub-agent in current context
  2. cc-sonnet - Claude Code CLI Sonnet 5.5
  3. cc-opus - floating Opus alias, currently Opus 5.5
  4. opus56 - Claude Code CLI Opus 5.6
  5. sonnet56 - Claude Code CLI Sonnet 5.6
  6. fable - floating Fable alias, currently Fable 5.2
  7. fable52 - Fable 5.2 explicit pin, 1M context
  8. fable51 - Fable 5.1 explicit pin, 1M context

  **Codex (OpenAI):** {usage status}
  9. codex - {X}% used - gpt-5.6-terra standard
  10. codex-spark - {X}% used - fast/low-cost coding tier
  11. codex-high - {X}% used - higher reasoning
  12. codex-xhigh - {X}% used - maximum reasoning
  13. sol - {X}% used - gpt-6.2-sol frontier tier
  14. terra - {X}% used - gpt-5.6-terra balanced tier
  15. luna - {X}% used - gpt-6-luna fast/affordable tier
  16. astra - {X}% used - gpt-6.3-astra explicit shorthand
  17. gpt54 - {X}% used - gpt-5.4 explicit shorthand
  18. gpt54-high - {X}% used - deep reasoning
  19. gpt54-xhigh - {X}% used - maximum reasoning
  20. gpt55 - {X}% used - gpt-5.5 explicit shorthand
  21. gpt55-high - {X}% used - deep reasoning
  22. gpt55-xhigh - {X}% used - maximum reasoning
  23. gpt52 - {X}% used - planning, research, analysis
  24. gpt52-high - {X}% used - deep reasoning
  25. gpt52-xhigh - {X}% used - maximum reasoning (30+ min tasks)

  **Gemini (Google):** {show each model's usage}
  26. gemini - {X}% used - 3.8-flash High via Antigravity, default Gemini shorthand
  27. gemini-high - {X}% used - 2.5-pro
  28. gemini-xhigh - {X}% used - 3-pro preview
  29. gemini25pro - {X}% used - 2.5-pro, stable/capable
  30. gemini25flash - {X}% used - 2.5-flash, fast/cost-effective
  31. gemini25lite - {X}% used - 2.5-flash-lite, fastest
  32. gemini3flash - {X}% used - 3-flash explicit
  33. gemini3pro - {X}% used - 3-pro, most capable
  34. gemini31pro - {X}% used - 3.1 Pro Preview if available
  35. gemini37 - {X}% used - 3.8-flash High, default 3.7 Flash alias
  36. gemini37-high - {X}% used - 3.8-flash High, latest deep reasoning
  37. gemini37-medium - {X}% used - 3.8-flash Medium, latest balanced Flash
  38. gemini37-low - {X}% used - 3.8-flash Low, latest fast tier
  39. argon - {X}% used - Argon High, AGY only
  40. argon-high - {X}% used - Argon High, AGY only
  41. argon-medium - {X}% used - Argon Medium, AGY only
  42. argon-low - {X}% used - Argon Low, AGY only
  43. carbon - {X}% used - Carbon High, AGY only
  44. carbon-high - {X}% used - Carbon High, AGY only
  45. carbon-medium - {X}% used - Carbon Medium, AGY only
  46. carbon-low - {X}% used - Carbon Low, AGY only
  47. hydrogen - {X}% used - Hydrogen High, AGY only
  48. hydrogen-xhigh - {X}% used - Hydrogen XHigh, AGY only
  49. hydrogen-high - {X}% used - Hydrogen High, AGY only
  50. hydrogen-medium - {X}% used - Hydrogen Medium, AGY only
  51. hydrogen-low - {X}% used - Hydrogen Low, AGY only
  52. neon - {X}% used - Neon High, AGY only
  53. neon-xhigh - {X}% used - Neon XHigh, AGY only
  54. neon-high - {X}% used - Neon High, AGY only
  55. neon-medium - {X}% used - Neon Medium, AGY only
  56. neon-low - {X}% used - Neon Low, AGY only
  57. agy - {X}% used - 3.8-flash High, default agy shorthand

  **Z.AI / OpenCode:** {usage status}
  58. zai - {X}% used - Z.AI GLM-4.7
  59. glm5 - {X}% used - Z.AI GLM-5.3 latest alias
  60. glm52 - {X}% used - Z.AI GLM-5.2 explicit pin
  61. glm53 - {X}% used - Z.AI GLM-5.3 explicit pin
  62. flash - {X}% used - Z.AI GLM-5.3-Flash multimodal, 3x quota, reasoning max
  63. glm53-flash - {X}% used - Z.AI GLM-5.3-Flash versioned alias of flash
  64. kimi - {X}% used - Kimi K2.5 via OpenCode
  65. opencode - {X}% used - OpenCode GLM-4.7

  **Synthetic:** {requests}/{limit} requests
  66. synthetic - Synthetic floating (currently DS V4.1 Flash)
  67. syn-flash - Synthetic floating (currently GLM-4.7-Flash)
  68. syn-kimi - Synthetic floating (currently Kimi-K3.1-Pro) vision
  69. syn-qwen - Synthetic floating (currently Inkling-2-Mini) vision
  70. syn-qwen38 - Synthetic Qwen3.8-27B vision
  71. syn-inkling - Synthetic Inkling-2-Mini vision
  72. synthetic-fast - Fast (2× quota)
  73. syn-flash-fast - Fast (2× quota)
  74. syn-kimi-fast - Fast (2× quota)
  75. syn-qwen-fast - Fast (2× quota)
  76. syn-qwen38-fast - Fast (2× quota)
  77. syn-inkling-fast - Fast (2× quota)
  78. syn-large-text - Floating
  79. syn-small-text - Floating
  80. syn-large-vision - Floating
  81. syn-small-vision - Floating
  82. syn-large-text-fast - Floating, 2× quota
  83. syn-small-text-fast - Floating, 2× quota
  84. syn-large-vision-fast - Floating, 2× quota
  85. syn-small-vision-fast - Floating, 2× quota
  86. syn-ergo-fast - Fast (2× quota)
  87. syn-glm53-fast - Fast (2× quota)
  88. syn-glm53-flash-fast - Fast (2× quota)
  89. syn-ds41-flash-fast - Fast (2× quota)
  90. syn-ergo - Synthetic Amazon Ergo beta text-only
  91. syn-glm53 - Synthetic GLM-5.3 beta text-only
  92. syn-glm53-flash - Synthetic GLM-5.3-Flash beta vision
  93. syn-ds41-flash - Synthetic DeepSeek V4.1 Flash 1214 vision
  94. deepseek - Synthetic DeepSeek V4.1 Flash 1214 (alias of syn-ds41-flash)

  **Local:** {usage status}
  95. local - local qwen3.6-35b-a3b, no quota
  96. qwen - local qwen3.6-35b-a3b, no quota
  97. devstral - local Devstral, no quota
  98. glm-local - local GLM-4.7 Flash, no quota
  99. qwen-small - local qwen3-4b, no quota
  100. qwen36 - local qwen3.6-35b-a3b, no quota
  101. qwen36-27b - local qwen3.6-27b, no quota

  Choose (1-101), or type model with flags (e.g., 'codex --worktree --loop'): _
<!-- END GENERATED: create-prompt-parallel-selection-menu -->

After selection:
- For parallel execution, run `/daplug:run-prompt 005 006 007 --model {selected_model} --parallel`.
- For sequential execution, run `/daplug:run-prompt 005 006 007 --model {selected_model} --sequential`.
- If the selected model is `claude`, `--model claude` may be omitted, but keeping it is valid.
- Add `--worktree`, `--loop`, or other flags if the user requested them.
- If the user typed model flags, append those flags instead of reconstructing them.
- If setting defaults, save the exact selected flags string with `python3 "$CONFIG_READER" set default_run_prompt_options "$SELECTED_FLAGS" --scope user` before executing.
</actions>
</parallel_scenario>

<sequential_scenario>
If you created MULTIPLE prompts that should run sequentially (dependent tasks):

<presentation>
Saved prompts:
- ./prompts/005-setup-foundation.md
- ./prompts/006-build-feature.md
- ./prompts/007-add-tests.md

What's next?

If `DEFAULT_RUN_OPTS` is set:
1. Run all prompts sequentially with your defaults ({DEFAULT_RUN_OPTS})
2. Run all prompts sequentially now
3. Run first prompt only
4. Review/edit prompts first
5. Save for later

Choose (1-5): _

If `DEFAULT_RUN_OPTS` is not set:
1. Run all prompts sequentially now
2. Run first prompt only
3. Review/edit prompts first
4. Save for later

Choose (1-4): _
</presentation>

<actions>
If running now, run `npx cclimits --json 2>/dev/null`, summarize current quota status, then present this model menu:

<!-- BEGIN GENERATED: create-prompt-sequential-selection-menu -->
  **Claude:** {usage status}
  1. claude - sub-agent in current context
  2. cc-sonnet - Claude Code CLI Sonnet 5.5
  3. cc-opus - floating Opus alias, currently Opus 5.5
  4. opus56 - Claude Code CLI Opus 5.6
  5. sonnet56 - Claude Code CLI Sonnet 5.6
  6. fable - floating Fable alias, currently Fable 5.2
  7. fable52 - Fable 5.2 explicit pin, 1M context
  8. fable51 - Fable 5.1 explicit pin, 1M context

  **Codex (OpenAI):** {usage status}
  9. codex - {X}% used - gpt-5.6-terra standard
  10. codex-spark - {X}% used - fast/low-cost coding tier
  11. codex-high - {X}% used - higher reasoning
  12. codex-xhigh - {X}% used - maximum reasoning
  13. sol - {X}% used - gpt-6.2-sol frontier tier
  14. terra - {X}% used - gpt-5.6-terra balanced tier
  15. luna - {X}% used - gpt-6-luna fast/affordable tier
  16. astra - {X}% used - gpt-6.3-astra explicit shorthand
  17. gpt54 - {X}% used - gpt-5.4 explicit shorthand
  18. gpt54-high - {X}% used - deep reasoning
  19. gpt54-xhigh - {X}% used - maximum reasoning
  20. gpt55 - {X}% used - gpt-5.5 explicit shorthand
  21. gpt55-high - {X}% used - deep reasoning
  22. gpt55-xhigh - {X}% used - maximum reasoning
  23. gpt52 - {X}% used - planning, research, analysis
  24. gpt52-high - {X}% used - deep reasoning
  25. gpt52-xhigh - {X}% used - maximum reasoning (30+ min tasks)

  **Gemini (Google):** {show each model's usage}
  26. gemini - {X}% used - 3.8-flash High via Antigravity, default Gemini shorthand
  27. gemini-high - {X}% used - 2.5-pro
  28. gemini-xhigh - {X}% used - 3-pro preview
  29. gemini25pro - {X}% used - 2.5-pro, stable/capable
  30. gemini25flash - {X}% used - 2.5-flash, fast/cost-effective
  31. gemini25lite - {X}% used - 2.5-flash-lite, fastest
  32. gemini3flash - {X}% used - 3-flash explicit
  33. gemini3pro - {X}% used - 3-pro, most capable
  34. gemini31pro - {X}% used - 3.1 Pro Preview if available
  35. gemini37 - {X}% used - 3.8-flash High, default 3.7 Flash alias
  36. gemini37-high - {X}% used - 3.8-flash High, latest deep reasoning
  37. gemini37-medium - {X}% used - 3.8-flash Medium, latest balanced Flash
  38. gemini37-low - {X}% used - 3.8-flash Low, latest fast tier
  39. argon - {X}% used - Argon High, AGY only
  40. argon-high - {X}% used - Argon High, AGY only
  41. argon-medium - {X}% used - Argon Medium, AGY only
  42. argon-low - {X}% used - Argon Low, AGY only
  43. carbon - {X}% used - Carbon High, AGY only
  44. carbon-high - {X}% used - Carbon High, AGY only
  45. carbon-medium - {X}% used - Carbon Medium, AGY only
  46. carbon-low - {X}% used - Carbon Low, AGY only
  47. hydrogen - {X}% used - Hydrogen High, AGY only
  48. hydrogen-xhigh - {X}% used - Hydrogen XHigh, AGY only
  49. hydrogen-high - {X}% used - Hydrogen High, AGY only
  50. hydrogen-medium - {X}% used - Hydrogen Medium, AGY only
  51. hydrogen-low - {X}% used - Hydrogen Low, AGY only
  52. neon - {X}% used - Neon High, AGY only
  53. neon-xhigh - {X}% used - Neon XHigh, AGY only
  54. neon-high - {X}% used - Neon High, AGY only
  55. neon-medium - {X}% used - Neon Medium, AGY only
  56. neon-low - {X}% used - Neon Low, AGY only
  57. agy - {X}% used - 3.8-flash High, default agy shorthand

  **Z.AI / OpenCode:** {usage status}
  58. zai - {X}% used - Z.AI GLM-4.7
  59. glm5 - {X}% used - Z.AI GLM-5.3 latest alias
  60. glm52 - {X}% used - Z.AI GLM-5.2 explicit pin
  61. glm53 - {X}% used - Z.AI GLM-5.3 explicit pin
  62. flash - {X}% used - Z.AI GLM-5.3-Flash multimodal, 3x quota, reasoning max
  63. glm53-flash - {X}% used - Z.AI GLM-5.3-Flash versioned alias of flash
  64. kimi - {X}% used - Kimi K2.5 via OpenCode
  65. opencode - {X}% used - OpenCode GLM-4.7

  **Synthetic:** {requests}/{limit} requests
  66. synthetic - Synthetic floating (currently DS V4.1 Flash)
  67. syn-flash - Synthetic floating (currently GLM-4.7-Flash)
  68. syn-kimi - Synthetic floating (currently Kimi-K3.1-Pro) vision
  69. syn-qwen - Synthetic floating (currently Inkling-2-Mini) vision
  70. syn-qwen38 - Synthetic Qwen3.8-27B vision
  71. syn-inkling - Synthetic Inkling-2-Mini vision
  72. synthetic-fast - Fast (2× quota)
  73. syn-flash-fast - Fast (2× quota)
  74. syn-kimi-fast - Fast (2× quota)
  75. syn-qwen-fast - Fast (2× quota)
  76. syn-qwen38-fast - Fast (2× quota)
  77. syn-inkling-fast - Fast (2× quota)
  78. syn-large-text - Floating
  79. syn-small-text - Floating
  80. syn-large-vision - Floating
  81. syn-small-vision - Floating
  82. syn-large-text-fast - Floating, 2× quota
  83. syn-small-text-fast - Floating, 2× quota
  84. syn-large-vision-fast - Floating, 2× quota
  85. syn-small-vision-fast - Floating, 2× quota
  86. syn-ergo-fast - Fast (2× quota)
  87. syn-glm53-fast - Fast (2× quota)
  88. syn-glm53-flash-fast - Fast (2× quota)
  89. syn-ds41-flash-fast - Fast (2× quota)
  90. syn-ergo - Synthetic Amazon Ergo beta text-only
  91. syn-glm53 - Synthetic GLM-5.3 beta text-only
  92. syn-glm53-flash - Synthetic GLM-5.3-Flash beta vision
  93. syn-ds41-flash - Synthetic DeepSeek V4.1 Flash 1214 vision
  94. deepseek - Synthetic DeepSeek V4.1 Flash 1214 (alias of syn-ds41-flash)

  **Local:** {usage status}
  95. local - local qwen3.6-35b-a3b, no quota
  96. qwen - local qwen3.6-35b-a3b, no quota
  97. devstral - local Devstral, no quota
  98. glm-local - local GLM-4.7 Flash, no quota
  99. qwen-small - local qwen3-4b, no quota
  100. qwen36 - local qwen3.6-35b-a3b, no quota
  101. qwen36-27b - local qwen3.6-27b, no quota

  Choose (1-101), or type model with flags (e.g., 'codex --worktree --loop'): _
<!-- END GENERATED: create-prompt-sequential-selection-menu -->

After selection:
- For all prompts, run `/daplug:run-prompt 005 006 007 --model {selected_model} --sequential`.
- For the first prompt only, run `/daplug:run-prompt 005 --model {selected_model}`.
- If the selected model is `claude`, `--model claude` may be omitted, but keeping it is valid.
- Add `--worktree`, `--loop`, or other flags if the user requested them.
- If the user typed model flags, append those flags instead of reconstructing them.
</actions>
</sequential_scenario>
