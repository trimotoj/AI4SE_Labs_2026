# Assessment by human lecturer

# Week 03 Prompting
- Awarded: 5b out of 5b
- Commentary: Breakdown below

## Task 1
- Awarded: 1b
- Commentary: okay choices; look up also a bit different prompting techniques, like CoT, ToT, think tags, few-shot

## Task 2
- Awarded: 1b
- Commentary: very nice and detailed, pretty much also completes Task 3; consider also violin plot for values like inference time; your Gemini handled the unsolvable case (line 67) nicely

## Task 3
- Awarded: 1b
- Commentary: certainly a good choice - makes the experiments robust against PK/FK remapping in a database; also has a weakness - what if two different restaurants have the same name?

## Task 4
- Awarded: 2b
- Commentary: great analysis and interpretations; consider also parametrical tests in your future analyses

# Week 04 Requirements
- Awarded: 0b out of 5b
- Commentary: Breakdown below

## Task 1
- Awarded: 0b
- Commentary: Nothing submitted
- Breakdown: N/A

# Week 05 Designing
- Awarded: 5b out of 5b
- Commentary: Breakdown below

## Task 1
- Awarded: 1.5b
- Commentary: nicely detailed analysis; the conversation feels like you are very clear about boundaries, assumptions and intent in all the interactions, if I picked that right, then it is a superb quality

## Task 2
- Awarded: 1.5b
- Commentary: great reiterations on the ADR; requests for mermaid, and illustrative scenarios are nice additions; the ADR features the important decision and its reasoning sections; suggested re-evaluation metrics are a nice touch

## Task 3
- Awarded: 2b
- Commentary: great that the skill features section for verification; nice that you observed some improvement in quality and speed (even if you doubt the methodics) of completing the task with a skill; the skill should save you a few interactions with the LLM as well reduce the burden of writing detailed prompts - if that is achieved, the skill has done its job and you saved some time/effort; the shortcomings of skill-enabled output can be ammended by refining the skill; the habit of storing completed (complex) tasks/sessions as skills and reusing them can help you create your own personal toolbox you can rely on

# Week 06 Implementation
- Awarded: 5.25b out of 5b
- Commentary: Breakdown below

## Task 1
- Awarded: 0.5b
- Commentary: CLI commands are the most reasonable option here, so nice; nice touch about the .git cleanup

## Task 2
- Awarded: 0.75b
- Commentary: you AST-aware chunking approach is very good (and that you considered various edge cases) along with fallback to line-based chunking; the line-based chunking should enable partial chunk overlap to avoid context-based information loss for border lines of the chunk; also no need to exclude non-code files - hollistic approach to reading the repository might yield extra information that is not (easily) found in the code; cool that you went an extra mile with explicit verification of your approach

## Task 3
- Awarded: 1.5b
- Commentary: great that you used an embedder model; for storage, a vector database would have been much more interesting then plain JSON, to try something new

## Task 4
- Awarded: 0.5b
- Commentary: cosine for vector similarity is the default, but usually also the best, so nice; nice addition with the optional filters

## Task 5
- Awarded: 1b
- Commentary: nice that the initial setup worked for most cases; great that you implemented the additional repair; also great that you recognize the specification vs. inconsistency

## Bonus 1
- Awarded: 1b
- Commentary: great that you recognize deterministic dependency resolving as the most reliable option while finding space for semantic similarity; same way that make the major steps of original pipeline more sophisticated; inclusion of repair loop is a nice touch

# Week 08 Dissecting
- Awarded: 6b out of 5b
- Commentary: task 2 - you are correct about state of the features - but if you wrote into chat window, would the 'prompt' execute or not? The way I read it, it should work - you just have to type the command name manually; task 10 - I am kind of curious about motivations of using web chat apps when harnesses such as in IDE are available (it is very valid, I am just curious about actual motivations) - is it for token saving, because for quick drafting it is easier to use, or perhaps because different models are available in different environments, I recommend digging a little into subagents stuff to at least identify one use case relevant for you, so that you are ready to use this when needed someday - myself, for those AI-generated assessements of your submissions, I have a mimo and a laguna agent defined, and orchestrator spawns one M and one L subagent for each student's repository (effectively 49x2 subagents) with restriction to 2 simultaneous agents at once - this way, each student is graded in their own context, and I easily run this as a single process

## Task 1 - System prompt
- Awarded: 0.5b

## Task 2 - Slash command
- Awarded: 0.5b

## Task 3 - AGENTS.md
- Awarded: 0.5b

## Task 4 - Profile / mode
- Awarded: 0.5b

## Task 5 - Skill
- Awarded: 0.5b

## Task 6 - Subagents
- Awarded: 0.5b

## Task 7 - MCP tools
- Awarded: 0.5b

## Task 8 - Rules
- Awarded: 0.5b

## Task 9 - Stored configuration
- Awarded: 1b

## Task 10 - Bonus: typical LLM workflow
- Awarded: 1b

# Week 09 Large Repository
- Awarded: 4.75b out of 5b
- Commentary: cool to run the experiments via a python script - that reduces interference from session/local/... cache of the harness among others; cool that you track a lot of details, including tool calls across tasks (hope I read the JSON right); well, I presumed the raster images with funny font would not really mitigate OCR these days, and you proved it (I take it that Codex read the actual screenshots I had supplied); the incentive was to make you assess the comparison manually the way you check your harness' outputs, so that the comparison is genuinly based on your opinion; the scores for 'basic' approach are already so good that other approaches do not have much room for improvement - I am surprised that the rude worked the way it did in your case (although very expensive token-wise) - when the results are already very good, rude mostly worsens them; the rude mostly helps when your agent jams and refuses to respect some rules or constraints (recently, mine refused to stop trying to access external directories despite repeated instructions not to until I wrote 'F*ck!!!'); the experiment's size/relevance is limited, the assignment was trying to be mindful of your tokens, hopefully you will keep these approaches in mind in future

## Task 1 - Basic
- Awarded: 1b

## Task 2 - Rude
- Awarded: 1b

## Task 3 - Hierarchic Agents.md
- Awarded: 1b

## Task 4 - Hierarchic Agents.md + Grep
- Awarded: 1b

## Task 5 - Comparison
- Awarded: 0.75b