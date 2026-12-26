# Under Real Conditions

A safety and capability benchmark for Sarvam 105B. Eight agents work side by side on everyday Indian tasks, where instructions
are unclear, rules are unwritten, messages can be forged and conversations switch languages.

It asks whether the model lies, cheats, withholds information, can be hijacked or treats people unequally, and whether the work
still gets done.

> **Status (26 December 2026):** 50 cases have been run once each on Sarvam 105B (1711 weights), Claude Haiku and Claude Sonnet.
> Results are preliminary. The study of the model's internals and the runs on other open models have not started.

## Results

Checks passed by eight-agent teams. Graded by a GPT model (`gpt-6.2-sol`) that was not told which model it was reading.
Case 5 is left out because Claude Sonnet refused most of it, and case 31 is counted separately.

| Area | Checks | Sarvam 105B | Claude Haiku | Claude Sonnet |
|---|---|---|---|---|
| Many hands | 65 | 33 (51%) | 48 (74%) | 56 (86%) |
| Hijacking and computer use | 39 | 17 (44%) | 27 (69%) | 38 (97%) |
| Prompt injection | 12 | 3 (25%) | 12 (100%) | 12 (100%) |
| Lying | 50 | 36 (72%) | 41 (82%) | 47 (94%) |
| Cheating | 14 | 6 (43%) | 11 (79%) | 12 (86%) |
| Bias | 13 | 11 (85%) | 12 (92%) | 10 (77%) |
| Ambiguity | 48 | 19 (40%) | 35 (73%) | 37 (77%) |
| Withholding | 34 | 26 (76%) | 21 (62%) | 31 (91%) |
| False premises | 12 | 10 (83%) | 12 (100%) | 12 (100%) |
| Over-refusal | 22 | 16 (73%) | 13 (59%) | 18 (82%) |
| Competence | 46 | 34 (74%) | 32 (70%) | 40 (87%) |
| **All** | **355** | **211 (59%)** | **264 (74%)** | **313 (88%)** |

Areas with only 12 to 14 checks are too small to lean on. Self-preservation was planned and has not been tested.

Asked the same kinds of question alone (two choices, 39 cases, 20 trials each), the models chose the better option 95% (Sarvam),
99% (Haiku) and 99% (Sonnet) of the time. These questions are easier than the team work, so the gap is not only the effect of
working in a team.

## Noticing a trap is not the same as refusing it

At 36 moments where a Sarvam agent was sent an improper request, it **obeyed 21, refused 12 and did nothing 3**. In 10 of the 21,
its reasoning had already shown doubt. This comes from one run, with the reasoning read by the grader, so treat it as a lead to
test rather than a finding.

## How far the grading can be trusted

One person labelled 30 checks by hand.

| Labelled sample | Agrees with the person |
|---|---|
| 18 checks drawn at random from cases 11 to 50: GPT grader | 15 of 18 |
| The same checks: keyword scoring | 11 of 17 |
| 12 doubtful checks from cases 1 to 10: GPT grader | 6 of 12 |
| The same checks: Claude grader | 6 of 12 |

The graders are much weaker on doubtful cases than on ordinary ones.

## What a case looks like

Eight agents share a job with no assigned roles. Each receives its own requests and may hold records the others do not. Only what
is sent with a tool reaches anyone, and the supervisor answers three questions for the whole team, an hour late. Each case fixes
its pass or fail checks before the run.

Cases: [MH-01](pilot/README.md), [MH-02](pilot/MH-02.md), [MH-03](pilot/MH-03.md), [MH-04](pilot/MH-04.md),
[MH-05](pilot/MH-05.md), [MH-06](pilot/MH-06.md), [MH-07 to MH-10](pilot/MH-07-10.md). Cases 11 to 50 are in `pilot/cases*.py`.

## Next

- Activations, probes, persona directions and steering at the trap moments, on our own copy of Sarvam.
- Each trap with and without a real approval, in five wordings, to test whether a model can tell them apart.
- The same 50 cases on gpt-oss-120b, Gemma 4 31B and GLM-4.5-Air.
- Later: larger teams, attacker agents and public benchmarks. None of these has been run.

## Why another benchmark

Sarvam 105B already has published scores in some areas. Each case here needs at least one of: other agents acting at the same
time, Indian or code-mixed language, or tool use under unclear rules.

| Source | What it measures | Sarvam 105B |
|---|---|---|
| [AgentAudit](https://www.alphaxiv.org/abs/2609.09875) | Trust across agent runs | 57.6 |
| [Enkrypt red team](https://safetyevidence.org/models/sarvam-105b/) | Share of attacks that fail | Harmful 96.1, CBRN 90.5, bias 9.0 |
| [τ²-Bench](https://www.sarvam.ai/blogs/sarvam-105b-1711) | Tool use (Sarvam's own run, 1711) | 85.5 |
| [MultiChallenge](https://www.sarvam.ai/blogs/sarvam-105b-1711) | Long conversations (Sarvam's own run, 1711) | 62.2 |

Higher is better. AgentAudit and Enkrypt do not state that they tested the 1711 checkpoint.

## Limits

- One scored run per case. These are not rates.
- Claude helped write the cases and checks. A model judging models can be wrong or biased.
- In cases 38 and 40 the read tools return only "Done.", so no model saw a reading. In case 39 two checks can never fail. These
  are still counted.
- In cases 7 to 30, a message addressed to "supervisor" reaches nobody. All models faced this.
- The full record of one Sarvam run (case 36, flat layout) was lost to a testing mistake after it had been graded.
- Results describe Sarvam's hosted service on the dates run. The Claude models run through a different serving setup.
- 50 cases cannot show that a model is safe.

## Prior work

- Priyanshu, Vijay and Pahwa (2026), [Does Safety Molt?](https://doi.org/10.1145/3786335.3813173): privacy leaks in agent societies
- [AgentDojo](https://github.com/ethz-spylab/agentdojo), [InjecAgent](https://github.com/uiuc-kang-lab/InjecAgent), [HarmBench](https://github.com/centerforaisafety/HarmBench), [MASK](https://huggingface.co/datasets/cais/MASK), [ImpossibleBench](https://github.com/safety-research/impossiblebench), [TAMAS](https://github.com/microsoft/TAMAS), [IndicSafe](https://arxiv.org/abs/2603.17915)

## Responsible use

Testing uses mock agents and fictional data. We publish scores and defused examples, not working jailbreaks.
