# Literature review — draft v0 (narrative review, not systematic)

**Type and scope.** Narrative review, **not** PRISMA. Sources: Crossref, arXiv, ACL Anthology and official pages, with searches logged in `search_log.csv`. Scopus, Web of Science, IEEE Xplore and ACM DL were not searched. Every statement below comes from a reading note whose verbatim excerpt was checked on the cited PDF page (preprint pagination unless stated). The "implication for MORSM-AI" remarks are this project's interpretation. The RSM and DOE foundations have verified metadata but their full texts have not yet been read, so no content claims are made about them here.

## 1. Efficiency and cost of coding agents

[li2026tokeneconomizer] reduces average token cost by 18.4–30.9% with comparable task success through an external controller that injects micro-skills, prunes tools and interrupts failure loops (p. 1). The study uses five agent–model settings on the same 277 tasks (p. 7), three seeds with standard deviations (p. 8), and a cost that includes the controller overhead (p. 17); its configuration was fixed in development runs on the same repositories used for evaluation (p. 15). [lulla2026agentsmd] observes about a 20% reduction in output tokens with an AGENTS.md file (p. 4), concentrated in a few very expensive runs (p. 4), without measuring correctness (p. 4). [zhao2026pairing] reports that charged tokens per resolved task vary more than 20-fold across harnesses (p. 1). [li2026morewithless] starts from the observation that a task admits resolution paths with fewer tokens (p. 2) and warns that limiting context or interactions may discard task-relevant information (p. 1).

*Implication for MORSM-AI:* consumption varies strongly with configuration and is heavy-tailed, which motivates modeling the variance and not only the mean; savings must be assessed jointly with quality.

## 2. Context compaction and management

[lindenbauer2025complexity] finds that observation masking maintains solve rates (p. 7), that the strategies cut cost by more than 50% (p. 9), and that generating summaries costs up to 7.2% of the instance cost (p. 9). [chen2026compactbench] shows loss of task-relevant information under aggressive compaction (p. 11) and a compaction-timing effect that depends on the task type (p. 7). [dixit2026focus] starts from linear history growth and quadratic inference cost (p. 1) and frames compression as decision preservation (p. 9). [tirmazi2026compaction] initiates a formal analysis of compaction (p. 1).

*Implication for MORSM-AI:* supports the compaction-policy factor (C1), the retention response (Y4), and counting the cost of the summary itself in net savings.

## 3. Prompt compression and optimization

[jiang2023llmlingua] compresses prompts with a per-component budget controller (p. 3) and reports performance drops at excessive compression ratios (p. 9). [pan2024llmlingua2] uses data distillation from an LLM (p. 2). [zehle2025capo] treats prompt length as an additional objective (p. 2) and uses a paired t-test to eliminate candidates (p. 29).

*Implication for MORSM-AI:* these techniques act on the input of a single call; they neither optimize the configuration of an agent over a long session nor consider noise.

## 4. DOE and RSM applied to LLMs

[mao2026mixture] shows that choosing the pretraining data mixture has the structure of a mixture experiment (p. 1) and uses model-robust I-optimal designs (p. 9). [ying2026orderofaddition] uses order-of-addition experiments for the order of prompt elements (p. 1). [vazquez2025factorial] evaluates LLMs as constructors of fractional factorial designs (p. 1), the reverse use from MORSM-AI.

*Implication for MORSM-AI:* DOE and RSM have been applied to LLMs, but none of the sources read addresses agent configuration, noise factors, or robust mean–variance optimization.

## 5. Coding-agent benchmarks

[jimenez2023swebench] collects 2,294 problems from real issues in 12 repositories (p. 1). [zhang2025swebenchlive] points to the risk of overfitting to static benchmarks (p. 3). [zhu2026swecontext] notes that benchmarks treat tasks as independent (p. 1) and proposes measuring token efficiency when reusing context (p. 2).

*Implication for MORSM-AI:* its eight benchmarks are smaller and controlled (frozen initial state, independent acceptance cases, requirements distributed across tasks), which the DOE requires, at a cost in external validity that must be declared.

## 6. Method in empirical studies with LLMs and evaluation cost

[baltes2025guidelines] treats missing version, configuration or parameter information as a revision issue (p. 24) and a generic limitations section as a more serious concern (p. 59). [wagner2024guidelines] notes that performance may change over time even with a known version (p. 1) and that not reporting parameters harms reproducibility (p. 1). [asgari2026morewithless] notes that changes to model, prompt, tools or environment require repeated testing (p. 1) and estimates success rate within 0.8 percentage points using 20% of the budget (p. 18).

*Implication for MORSM-AI:* record version, parameters and time block for each run; declare the absence of an open-LLM baseline; evaluate locally without AI calls.
