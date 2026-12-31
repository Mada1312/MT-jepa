# JEPA for AI Systems

## What this project does

JEPA-GLN is an experimental JEPA-style predictive model for formal-proof
and state-prediction tasks. Given a heavily masked view of a problem state
(up to 99% masking in the reported evaluation), it predicts the hidden
state rather than generating free text. A separate verifier (Lean) then
checks the resulting proof. Prediction and verification are deliberately
kept apart: the model proposes, the verifier decides.

## The three roles an AI system can give it

1. **State-prediction layer.** The model estimates the hidden or next
   state of a structured problem from a partial view. An AI system can
   use that prediction to rank candidate next steps, prune search
   branches, or decide where to spend expensive reasoning and tool calls.
2. **Router.** The prediction can route work: easy or high-confidence
   states go to a fast path, ambiguous states go to a stronger model, a
   classical solver, or a human. Routing decisions should be driven by
   measured accuracy and abstention behavior, not by the model's own
   confidence alone.
3. **Judge / critic.** As an independent checker, the model can score
   whether a proposed state or proof step is consistent with the masked
   context before a costly verifier runs. It is an advisory judge only:
   final acceptance belongs to the deterministic verifier or test suite,
   never to the predictive model itself.

## How an AI system would use it in practice

- Encode the current problem state and mask the parts the model must
  infer.
- Run the model to obtain a predicted state, plus ambiguity/abstention
  signals where available.
- Use the prediction to order candidate actions or proof steps, then
  verify the chosen path with the real verifier (Lean), tests, or
  another deterministic check.
- Log disagreements between prediction and verification; those cases are
  the training and evaluation signal for the next iteration.
- Keep a classical fallback (for example the accelerated BFS baseline in
  this repository) and route to it whenever the model abstains or the
  verifier rejects the prediction.

## Measured status (2026-12-31)

- Qualification: **PASS — SHADOW ONLY.** The model is qualified for
  shadow/advisory evaluation, not for production decisions.
- CPU gate: **FAIL.** The optimized model runs in 0.2783s median CPU
  versus 0.0904s for the accelerated BFS baseline; the target against
  that baseline is 0.0768s and was not met. No CPU saving is claimed.
- Accuracy on the reported evaluation (10 seeds): 1,050/1,050 correct
  answers per seed, 0 wrong answers, 0 unjustified abstentions, including
  150/150 at 99% masking.
- Verification dominates cost: 98.22% of the full hybrid's CPU time, so
  verifier cost — not model cost — is the current bottleneck.

## Honest limits

- **Shadow only.** Do not use this model as a production decision-maker.
  Run it beside a verified path and compare outputs first.
- **CPU gate failed** against the fastest classical baseline. Treat any
  speed claim against weaker baselines as historical, not as a saving.
- **Frozen weights are not published.** This repository contains source,
  records, logs, and reports, but not the trained weights, so the exact
  frozen model cannot be run from this package alone.
- Results come from a single-VM concurrent experiment; timings vary by
  machine and are not isolated bare-metal latency.

## License

Licensed under either of Apache License, Version 2.0
([LICENSE-APACHE](LICENSE-APACHE)) or the MIT license
([LICENSE-MIT](LICENSE-MIT)), at your option.
