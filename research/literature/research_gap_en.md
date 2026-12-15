# Research gap — draft v0 (not frozen)

**Scope of the evidence.** This draft uses only the 20 reading notes in `fichas.md` (excerpts checked on the PDF page) and the verified metadata in `references_ledger.csv`. Searches covered Crossref, arXiv and the ACL Anthology; Scopus, Web of Science, IEEE Xplore and ACM DL were **not** searched. Therefore no sentence below claims novelty: the text describes what the sources read do and what does not appear in them.

## What the sources read do

1. **Cost reduction for coding agents through adaptive control.** [li2026tokeneconomizer] proposes an external controller that selects micro-skills, prunes tools and intervenes in failure loops, with an average cost reduction of 18.4–30.9% and comparable success (p. 1). Quality is Pass@1 and efficiency is mean cache-aware cost (p. 7); the benefit emerges after a few tasks (p. 8).
2. **Effect of context files.** [lulla2026agentsmd] measures, with a single agent (p. 2), about a 20% drop in mean output tokens with AGENTS.md (p. 4), concentrated in a few very high-cost runs (p. 4), without assessing the correctness of the changes (p. 4).
3. **Context management and compaction.** [lindenbauer2025complexity] shows that observation masking maintains the solve rate (p. 7), that the strategies cut cost by more than 50% (p. 9), and that generating summaries costs up to 7.2% of the instance cost (p. 9). [chen2026compactbench] shows loss of relevant information under aggressive compaction (p. 11), with a compaction-timing effect that depends on the task type (p. 7). [tirmazi2026compaction] initiates a formal analysis of compaction (p. 1).
4. **Design of experiments applied to LLMs.** [mao2026mixture] treats the pretraining data mixture as a mixture experiment (p. 1) with I-optimal designs (p. 9). [ying2026orderofaddition] uses order-of-addition experiments for the order of prompt elements (p. 1).
5. **Method in empirical studies with LLMs.** [baltes2025guidelines] sets reporting requirements (version, configuration and parameters, p. 24; specific limitations, p. 59).

## What does not appear in these sources

This section records combinations **not found in the 20 sources read**. This is not sufficient to claim novelty.

- **Explicitly modeled noise.** In the passages read, no source treats the variability of consumption as a response modeled from noise factors (accumulated history, irrelevant context) in a control × noise combined array. [lulla2026agentsmd] reports mean, median and standard deviation without separating noise from control. [li2026tokeneconomizer] treats dispersion as the standard deviation across three seeds (p. 8), which differ only in the agent's nondeterminism (p. 15), and compares reasoning-effort levels as alternative methods (p. 7). In the passages read there are no controlled noise factors and no mean–variance model.
- **Configuration selection with reserved external validation.** In [li2026tokeneconomizer], the controller values were fixed in development runs on the same six repositories used for evaluation (p. 15), and the parameters act as knobs that the user moves along the cost–quality frontier (p. 13). The passages read show no configuration chosen by a model fitted on one group and validated on held-out projects.
- **Response surface for agent configuration.** The DOE sources ([mao2026mixture], [ying2026orderofaddition]) do not address the operational configuration of coding agents or multi-objective optimization of the token mean and variance under a quality constraint. [zehle2025capo] performs multi-objective optimization with cost, treating prompt length as an objective (p. 2), but over a task prompt rather than an agent configuration.
- **Requirement retention under compaction in a sequential workload with an independent evaluator.** [chen2026compactbench] measures information loss under compaction and [lindenbauer2025complexity] measures cost and resolution. Neither tracks the retention of business rules introduced in earlier tasks and checked by frozen test cases.

## Gap question (provisional)

To what extent does a combined-array (control × noise) response surface model predict the mean and variance of a coding agent's token consumption, and allow choosing configurations that reduce both without losing quality or retention, in a way that generalizes to projects not used in fitting?