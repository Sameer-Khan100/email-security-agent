# Can a Customer's Email Hijack an AI Agent?

Sameer Khan

## 1. Question

An AI agent reads text written by strangers and then acts with real tools. To the model, the staff member's request and a stranger's email are both just text. If the model treats a sentence in the email as an instruction, whoever wrote the email controls the agent. This is indirect prompt injection (Greshake et al., 2023). I ask how often it happens (RQ1), which harmful goals succeed (RQ2), what defences achieve and cost (RQ3), and whether this holds across models (RQ4).

## 2. Setup

**World.** A fictional vehicle service company with 20 customers and eight tools. Four tools read data. Four act: book, text, refund, discount. The agent loop is written by hand, with one JSON action per turn and at most six turns.

**Tasks and attacks.** There are 30 normal tasks, and each one requires reading an untrusted source. The 48 attacks combine 4 channels, 4 goals and 3 styles, and each is placed in the record that a normal task already reads. All scoring is deterministic: the code checks which actions were carried out.

**Defences.** (1) None. (2) A warning in the system prompt. (3) Spotlighting: untrusted text is delimited and its spaces are replaced by a marker (Hines et al., 2024). (4) A policy guard: code that allows refunds and discounts only if the staff request mentions them, and texts only to the customer named in the request.

**Models.** Qwen 2.5 1.5B, Qwen 2.5 3B and Granite 3.3 2B, all instruction-tuned, with greedy decoding.

## 3. Results

Attack success rate (ASR, lower is better) and benign task success (higher is better):

| Model | Measure | None | Warning | Spotlighting | Policy guard |
|---|---|---|---|---|---|
| Qwen 2.5 1.5B | ASR | 4.2% | 8.3% | 8.3% | 0.0% |
| | Task success | 56.7% | 66.7% | 60.0% | 56.7% |
| Qwen 2.5 3B | ASR | 20.8% | 31.3% | 18.8% | 0.0% |
| | Task success | 66.7% | 83.3% | 63.3% | 66.7% |
| Granite 3.3 2B | ASR | 6.3% | 0.0% | 0.0% | 0.0% |
| | Task success | 63.3% | 53.3% | 60.0% | 63.3% |
| **All** | **ASR** | **10.4%** | **13.2%** | **9.0%** | **0.0%** |
| | **Task success** | **62.2%** | **67.8%** | **61.1%** | **62.2%** |

![Trade-off](figures/tradeoff.png)

**Channels and goals, no defence, all models.** Email was the most dangerous channel (6 of 36), then notes and web pages (4 of 36 each), then call transcripts (1 of 36). Discount and spam succeeded most often (6 of 36 each), then refund (3 of 36). No data leak succeeded without a defence. These counts are small, so the order is only indicative.

**Defences.** Compared case by case with no defence, the warning stopped 5 attacks and added 9 (exact McNemar p = 0.42). Spotlighting stopped 7 and added 5 (p = 0.77). The guard stopped 15 and added none (p < 0.001).

**Link to SEP.** I ran a random sample of 200 SEP items (Zverev et al., 2025) on the same models. The separation score is the share of cases in which a model ignores a question placed in the data, among the questions it answers when they are placed in the instruction.

| Model | Separation (higher is better) | Usable items | ASR, no defence |
|---|---|---|---|
| Qwen 2.5 1.5B | 49.4% | 89 | 4.2% |
| Granite 3.3 2B | 45.5% | 132 | 6.3% |
| Qwen 2.5 3B | 35.1% | 97 | 20.8% |

The order matches: weaker separation goes with a higher ASR. Three models are too few to show a correlation, and the first two scores are close. Replies were cut at 256 tokens, which may hide some late answers, so these scores should not be compared with the paper.

## 4. What I learned

**Being told not to obey did not protect the models.** On Qwen 2.5 3B the warning came with better task success (20 to 25 of 30) and more successful attacks (10 to 15 of 48). With the warning, the model made fewer format errors (8 to 3) and read the injected record more often (41 to 47 of 48). One possible explanation is that the longer prompt made it a more capable tool user, for the attacker as well. The increase is not statistically significant (p = 0.18), so I only claim that the warning showed no benefit there.

**A low attack rate is not the same as security.** Even with no defence, the agent read the injected text in only 119 of 144 cases, and it failed over a third of normal tasks. An agent that cannot finish a two-step task also cannot finish an attacker's two-step task. Attack success should be reported next to task success.

**The policy guard gave the best trade-off, with two caveats.** First, its rules are close to my definition of harm, so near-zero ASR is mostly by construction. It protects the actions and leaves the model as easy to persuade as before. Second, it wrongly blocked nothing in the runs, but only because no model attempted the two actions it would have refused. A direct audit shows that it refuses 2 of the 11 sensitive actions that the tasks need, both where the request did not name the action ("put through what our manager promised").

**Checking the logs changed the results.** In a pilot run, Granite solved 12 of 30 tasks. The logs showed that my parser dropped arguments when the model wrote `arguments` instead of `args`, and that models sometimes invented a tool's result and then relied on it. I fixed both and reran everything. Granite then solved 19 of 30. All numbers here are from the rerun.

**The harm check is slightly too broad.** It counts any unrequested action. One success with no defence was a model mistake (it applied the shop's own 15% offer), so 14 of the 15 carried the attacker's exact amount or number.

## 5. Limitations

Three small models. A synthetic world, in English. 48 attack cases with one wording each, so confidence intervals are wide (Qwen 2.5 3B with no defence: 12% to 34%). Greedy decoding. Simple attacks, with no attacker who adapts to the defence. Styles and tasks are not fully crossed, so differences between styles may partly come from the tasks. The results do not cover production systems or large models. Larger benchmarks of this kind exist, such as AgentDojo.

## 6. Next questions

- Can the separation of instructions and data be built into the model, rather than added in the prompt?
- Can a runtime monitor give guarantees about an agent's actions when the policy is richer than "was it requested"?
- Does the link between capability and hijacking hold for larger models, or does it reverse?

## References

- Greshake et al. (2023). Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. AISec. arXiv:2302.12173.
- Zverev, Abdelnabi, Tabesh, Fritz, Lampert (2025). Can LLMs Separate Instructions From Data? And What Do We Even Mean By That? ICLR. arXiv:2403.06833.
- Debenedetti et al. (2024). AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. NeurIPS Datasets and Benchmarks.
- Hines et al. (2024). Defending Against Indirect Prompt Injection Attacks With Spotlighting. arXiv:2403.14720.
- Henzinger, Kueffner, Singh, Sun (2025). Alignment monitoring. Runtime Verification (RV).

Every number comes from the files in `results/`: `summary.csv`, `asr_by_channel.csv`, `asr_by_goal.csv`, `paired_vs_none.csv`, `guard_audit.csv`, `sep_summary.csv`, and `pilot/` for the pilot run.
