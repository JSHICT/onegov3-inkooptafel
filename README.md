# onegov3-inkooptafel — team JSHICT

Gebaseerd op de starter govtechnl/onegov3-inkooptafel.

Built at OneGov Hackathon #3 (9–10 December 2026), challenge 2 "Van beleid naar inkooptafel".

**Status: plan, at the start of day 1.** This README describes what team JSHICT intends to
build. Apart from the starter code inherited from govtechnl/onegov3-inkooptafel, nothing in
this repository is our own work yet, and nothing here is claimed to work. Fields we do not
know yet say "nog in te vullen" and are filled in as the work lands.

## What it does (planned)

Takes a SEAL level and the scope of a procurement (a handful of yes/no questions a buyer can
answer) and returns a focused requirement set: every selected requirement with its public
source, and every requirement left out with a reason in plain Dutch.

The deliverable is a justified list, not a score. Requirements that follow from law stay in;
requirements that do not fit this purchase drop out with the reason attached.

## Run it

Nog in te vullen. We have not written any tool of our own yet.

The starter's optional Python tooling can be run as documented in
[tooling/README.md](tooling/README.md); `inkooptafel/selectie.py` (step 03, SEAL level plus
scope to a focused set) is starter code, not ours. One example command per demo case is added
here once our own version runs.

## Where the rules live

No decision is to be made by a language model (M4, X1).

- Scope vocabulary: nog in te vullen
- Rules (`applies_when` + reason): nog in te vullen
- Tests: nog in te vullen (command: nog in te vullen)

Starter material we build on: `data/svb-maatregelen.yaml`, `data/sources.yaml`,
`data/toets.yaml` and the schemas in `data/schemas/`.

## Worked cases

Planned: at least two cases of different scope (M1), taken from the starter's
[cases/](cases/) folder. Which cases, and where their output lands: nog in te vullen.

## GreenPT

Planned use: a plain-language explanation of the outcome for the buyer. Not for the SEAL
level, not for the classification, not for the selection.

- Model (pinned name and version): `deepseek-v4.1-flash-1017`, the 17 October 2026 snapshot of
  DeepSeek V4.1 Flash on GreenPT, temperature 0.1, max 3000 tokens. Pinned in
  [`submissions/JSHICT/regels/ai.yaml`](submissions/JSHICT/regels/ai.yaml). Chosen because it is
  the only chat model in GreenPT's catalogue with a fixed snapshot date in its name.
- Called from: `roep_aan()` in
  [`submissions/JSHICT/motor/uitleg/greenpt.py`](submissions/JSHICT/motor/uitleg/greenpt.py)
  (standard-library `urllib`, `POST https://api.greenpt.ai/v1/chat/completions`), only via
  `leg_uit()` in `motor/uitleg/uitleg.py`, and only after the user clicks "Leg uit in gewone taal"
  (`POST /api/uitleg` in `submissions/JSHICT/app/server.py`).
- Prompts: [`submissions/JSHICT/regels/prompts/`](submissions/JSHICT/regels/prompts/) (`uitleg.md`).
- Prompts and responses logged in: `submissions/JSHICT/logboek/greenpt-YYYYMMDD.jsonl`, one JSON
  line per call with time, model, prompt hash, the input sent, the raw answer and the result of the
  check; never the key. These files stay local (`.gitignore`); `logboek/VOORBEELD.jsonl` shows the
  format with a fake-model line.
- What is sent: only the SEAL level with its origin, the counters, and per requirement its ID,
  title, list (bestek, actielijst, controleren, weggelaten) and reason or trace. Not sent: the
  free-text "wat ga je aanschaffen", the organisation, the name of the purchase or case, the
  questionnaire answers, the user's own reason for a level, or full requirement texts. One
  function decides this: `schone_invoer()` in `motor/uitleg/invoer.py`, also used by the tests.
- Check after the call (plain code, no AI): strict JSON, every paragraph names at least one ID,
  every named ID exists in the outcome. If the check fails, the answer is discarded and the screen
  says "De uitleg kwam niet door de controle" with the reason. The selection never changes.

The key is read from the environment or from `submissions/JSHICT/.env` (`GREENPT_API_KEY`),
which is ignored by git. Without a key the tool works fully and shows "Geen GreenPT-sleutel
ingesteld". For a demo without a key, start the server with `INKOOPTAFEL_NEPMODEL=1`: the screen
then says clearly that the explanation comes from a fake model.

## Assumptions and limitations

- Nothing here has been demonstrated yet; this is the starting state of day 1.
- SVB measures are concept material, not adopted policy.
- Which parts of a case are simulated or assumed: nog in te vullen.

## Licence

Code: Apache-2.0 ([LICENSE](LICENSE)). Rules, data and docs: CC BY 4.0
([LICENSE-DATA](LICENSE-DATA)). Both come unchanged from the starter.

Exception: material in `resources/svb/` and the measure texts in `data/svb-maatregelen.yaml`
come from the SVB and are not automatically covered by these licences (see
[resources/svb/README.md](resources/svb/README.md), "Use and licence").

## Team

Team name: JSHICT. Members: nog in te vullen.
