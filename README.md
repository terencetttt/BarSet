# BarSet

**Staked interview guarantees on GenLayer Bradbury Testnet. Employers lock GEN. AI validators judge fit. The verdict gates the payout — not a human, not a centralized server.**

---

## What Is BarSet?

An employer posts a role and locks a real GEN bounty as an "interview guarantee." A candidate submits their CV against that role. Multiple independent AI validators assess whether the candidate's real, demonstrated qualifications substantively meet the role's requirements — not just whether their CV echoes the same keywords. If validators reach consensus that the candidate meets the bar, the locked bounty is released to them.

This is not an advisory tool. The AI verdict directly controls a real fund transfer.

---

## Why It's Built This Way

An earlier project of ours (ChainSolve, a decentralized AI problem-solver) was rejected from the GenLayer builder program with this feedback:

> *"The application functions purely as an advisory AI planner without any trust-sensitive outcomes, token locks, escrows, or dispute resolution. A centralized web server could perform these LLM queries much faster and cheaper... the validator criteria are essentially shape-only, verifying only the structure of the JSON rather than fact-checking the actual substance."*

BarSet is the direct fix. Two design decisions specifically address this:

1. **Locked, value-bearing stakes.** `post_role` is a `@gl.public.write.payable` function — the employer must send real GEN to post a role. That GEN sits locked until consensus decides its fate.
2. **Substantive consensus criteria.** The `prompt_non_comparative` criteria explicitly instructs validators that keyword overlap is insufficient — they must judge genuine qualification match, with a fail-safe default to `DOES_NOT_MEET_BAR` if evaluation ever fails or is ambiguous.

---

## How It Works

```
Employer posts role + locks GEN bounty
        ↓
Candidate submits CV against that role
        ↓
Independent AI validators assess substantive fit
        ↓
prompt_non_comparative reaches consensus (~3-5 min on Bradbury)
        ↓
MEETS_BAR  → bounty credited to candidate (pull-payment)
DOES_NOT_MEET_BAR → bounty stays locked, open to other candidates
        ↓
Candidate calls withdraw_bounty() to claim earned GEN
```

---

## Contract Functions

**Write**
- `post_role(title, job_description)` — `payable`; locks the sent GEN as the role's bounty
- `submit_candidacy(role_id, cv_text)` — triggers AI consensus on fit; gates payout eligibility
- `withdraw_bounty()` — pull-payment claim of any bounty the caller has earned

**Read**
- `get_role(id)`, `get_all_roles()`, `get_role_count()`
- `get_candidacy(id)`, `get_all_candidacies_for_role(role_id)`, `get_candidacy_count()`
- `get_withdrawable_balance(address)`

---

## Verified Behavior (Bradbury Testnet)

| Step | Status |
|---|---|
| Bounty locks correctly on `post_role` | ✅ Confirmed on-chain |
| AI reaches substantive, well-reasoned verdict | ✅ Confirmed — returned `MEETS_BAR`, HIGH confidence, specific skill-by-skill reasoning |
| Verdict gates `bounty_claimed` / `status` | ✅ Confirmed — flipped to `1` / `FILLED` on approval |
| `withdraw_bounty()` transfers GEN | Transfer method corrected to the documented `gl.emit_transfer()` API after diagnosing an execution error via the block explorer |

---

## Design

The interface uses a deliberately minimal, high-contrast aesthetic: pure black background, a single large geometric display typeface (Space Grotesk), tracked-out monospace micro-labels with hairline rules, and one indigo-violet gradient accent used sparingly. The goal is a feel closer to an AI research lab's product than a typical crypto dashboard — restrained, confident, text-led.

---

## Key Technical Decisions

**Pull-payment over push-payment.** `withdraw_bounty()` is a separate transaction from the verdict logic in `submit_candidacy`. This is standard smart contract security practice — it avoids reentrancy risk and isolates the value-transfer surface to one auditable function.

**Fail-safe defaults to no payout.** If JSON parsing fails at any stage or the verdict is malformed, the contract defaults to `DOES_NOT_MEET_BAR`. When real money is on the line, an error must never accidentally result in a payout.

**Defensive JSON extraction.** The outer parser extracts the JSON object from `prompt_non_comparative`'s return by locating the first `{` and last `}`, rather than assuming a clean parseable string — this hardened an early parsing failure encountered during testing.

**`gl.emit_transfer()` for native GEN transfer.** Verified against official GenLayer documentation after an initial incorrect API guess (`gl.evm.send`) produced a clear "Execution Error" on the block explorer, which was the diagnostic signal that led to the fix.

---

## Local Development

```bash
git clone https://github.com/terencetttt/BarSet.git
cd BarSet
npm install
```

Create `.env`:
```
VITE_CONTRACT_ADDRESS=0x678F38e7B640F5a1BF66c60906deda3661b56a0e
```

```bash
npm run dev
```

---

## Network

- **Chain:** GenLayer Bradbury Testnet (Chain ID: 4221)
- **Contract:** `0x678F38e7B640F5a1BF66c60906deda3661b56a0e`
- **Explorer:** [View on GenExplorer](https://explorer-bradbury.genlayer.com/address/0x678F38e7B640F5a1BF66c60906deda3661b56a0e)

---

## Built By

[@terencetttt](https://github.com/terencetttt) — building on GenLayer Bradbury as part of the GenLayer Developer Program.
