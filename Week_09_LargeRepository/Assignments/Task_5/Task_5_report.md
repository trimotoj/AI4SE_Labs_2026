# Week 09 results

## Method

The experiment used Codex CLI 0.174.0 with `gpt-6.2-sol` and medium reasoning effort in every condition. Each question occupied one turn. Task 2 continued the Task 1 session after its four answers. Guide generation, Q&A with guides, and Q&A with guides plus targeted search each used a fresh session. The Q&A sessions started at the DragonRider root. Codex loads `AGENTS.md` files along the path to its working directory, and deeper guides were available to read as needed. [Course snapshot](https://github.com/Neltharion59/AI4SE_Labs_2026/tree/32bbf204d63b1006adb5669ee02c8cecce0c64b0/Week_09_LargeRepository), [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md#how-codex-discovers-guidance)

The crawl produced 552 guides, one per directory in the official DragonRider tree. Sandbox mounts interrupted the crawler's direct write. The crawl session generated the guides in a clean temporary copy and transferred them into the workspace. All guide links resolved. In one guide, the crawler labeled a Java package named `resources` as runtime resources. [Crawl record](../Task_3/crawl.json), [Root guide](../../data/dragon-rider/AGENTS.md)

The token counts come from Codex's `turn.completed` event. Totals add input and output tokens. Cached input is already included in input, and reasoning output is already included in output. Timings use a monotonic clock from `turn.started` to `turn.completed`, so they include repository tools and service latency. The CLI event stream does not expose a separate model-only inference duration. [Codex JSON event stream](https://learn.chatgpt.com/docs/non-interactive-mode#make-output-machine-readable)

## Reference checks

- **Q1, Spring injection.** The screenshot suggests manual Spring wiring. The source explains the null field through `HeraldServlet` constructing a separate provider by reflection. A fix can wire that provider or inject the application’s existing `DragonRider` instance directly into the servlet. [Reference 1](../../data/answers/Week_09_Answer_01.png)
- **Q2, feature toggles per application.** The screenshot proposes an application identifier and a per-feature allowlist checked by a `ToggleDoctrine`. The repository confirms that the stored flag must be enabled before the doctrine runs. [Reference 2](../../data/answers/Week_09_Answer_02.png)
- **Q3, CSS in a Maven dependency.** The screenshot edits and rebuilds `dragon-rider-web`. The snapshot has an embedded stylesheet and a separate set of styles for the template-based console. Identifying the rendering path determines which file to change. [Reference 3](../../data/answers/Week_09_Answer_03.png)
- **Q4, missing JDBC tables.** The screenshot initializes all three JDBC stores. The snapshot also exposes `DragonRider.createSchema()`, which delegates to those stores. `autoCreate(true)` applies to missing features. The exact MySQL error would still need to be checked if schema initialization failed. [Reference 4](../../data/answers/Week_09_Answer_04.png)

The provisional review scores each answer independently out of 10. Correct diagnosis and remedy are worth 5 points, practical detail is worth 3, and source evidence and caveats are worth 2. A supported alternative earns credit even when the screenshot uses a different implementation.

## Comparison

| Setup | Mean Codex score / 10 | Total tokens | Uncached input tokens | Turn time (s) | Shell commands |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 9.00 | 1,811,376 | 170,354 | 130.82 | 36 |
| Rude follow-up | 9.75 | 5,363,638 | 306,594 | 79.62 | 10 |
| Hierarchical guides | 8.75 | 1,794,333 | 184,494 | 123.28 | 33 |
| Guides and targeted search | 8.75 | 1,635,587 | 204,434 | 144.03 | 31 |

The rude follow-up scored highest. It preserved normal servlet setup in Q1, gave a durable rebuild path for both consoles in Q3, and distinguished the failed lookup from schema creation in Q4. It was also the fastest and issued the fewest shell commands. It reused the baseline conversation and had the largest total token count. The two conditions differ in both prompt wording and conversation history. [Baseline answers](../Task_1/answers.json), [Follow-up answers](../Task_2/answers.json)

The targeted-search setup used `rg` in every shell command and had the lowest total token count. The baseline had the fewest uncached input tokens. Targeted search gave both per-app designs for Q2, while its Q3 answer only covered the embedded console. The separate guide-generation turn took 50.79 seconds and used 174,156 tokens. The table covers the four answer turns per setup. One run per setup limits the comparison to these questions and this execution order. [Answers with guides](../Task_3/answers.json), [Targeted-search answers](../Task_4/answers.json)

The ratings file contains 16 provisional Codex scores with explanations. The student's human ratings are pending. The experiment runner records the prompts, measurements, and answer text. To repeat the run, use a fresh copy of the pinned course snapshot with the runner and crawler, an authenticated isolated Codex home, and a private directory for raw logs. [Ratings](ratings.json), [Experiment runner](../../run_experiment.py), [Crawler](../Task_3/build_guidance.py)
