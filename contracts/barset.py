# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
from dataclasses import dataclass
import json
import typing

# ─────────────────────────────────────────────────────────────
#  HireBounty
#  Employer locks a GEN bounty on a role. Candidates submit their
#  CV against that role. AI validators reach consensus on whether
#  the candidate genuinely meets the bar. If MEETS_BAR, the bounty
#  is credited to the candidate, who then withdraws it (pull
#  pattern — safer than a push transfer, avoids reentrancy).
#
#  This is deliberately different from a pure advisory tool:
#  the AI verdict directly gates a real GEN payout. Being wrong
#  costs the employer's locked bounty or denies a candidate a
#  real reward — genuine stakes, not just advice.
# ─────────────────────────────────────────────────────────────

@allow_storage
@dataclass
class RoleRecord:
    id:               u256
    employer:         str
    title:            str
    job_description:  str
    bounty_amount:    u256      # locked GEN, in wei-equivalent smallest unit
    bounty_claimed:   u256      # u256(1) once bounty has been paid out, else u256(0)
    status:           str       # OPEN | FILLED


@allow_storage
@dataclass
class CandidacyRecord:
    id:               u256
    role_id:          u256
    candidate:        str
    cv_text:          str
    verdict:          str       # MEETS_BAR | DOES_NOT_MEET_BAR
    match_summary:    str
    skills_match:     str
    gap_analysis:     str
    confidence:       str       # HIGH | MEDIUM | LOW


class HireBounty(gl.Contract):
    role_count:       u256
    roles:            TreeMap[u256, RoleRecord]

    candidacy_count:  u256
    candidacies:      TreeMap[u256, CandidacyRecord]

    # Pull-payment ledger: address -> u256 amount owed (withdrawable)
    withdrawable:     TreeMap[str, u256]

    # Tracks whether a candidate has already tried a given role,
    # to prevent spamming the same role repeatedly.
    # key: "{role_id}_{candidate_address}"
    attempted:        TreeMap[str, u256]

    def __init__(self):
        self.role_count      = u256(0)
        self.candidacy_count = u256(0)

    # ── WRITE: Employer posts a role + locks a bounty ─────────────────

    @gl.public.write.payable
    def post_role(self, title: str, job_description: str) -> None:
        sender = str(gl.message.sender_address)
        bounty = gl.message.value  # GEN sent along with this transaction

        if bounty <= 0:
            raise Exception("Must lock a non-zero GEN bounty to post a role")

        role_id = self.role_count

        record = RoleRecord(
            id              = role_id,
            employer        = sender,
            title           = title,
            job_description = job_description,
            bounty_amount   = u256(int(bounty)),
            bounty_claimed  = u256(0),
            status          = "OPEN",
        )

        self.roles[role_id] = record
        self.role_count = u256(int(self.role_count) + 1)

    # ── WRITE: Candidate submits CV against a role ─────────────────────

    @gl.public.write
    def submit_candidacy(self, role_id: int, cv_text: str) -> None:
        sender = str(gl.message.sender_address)
        key    = u256(role_id)

        if key not in self.roles:
            raise Exception("Role not found")

        role = self.roles[key]

        if role.status != "OPEN":
            raise Exception("This role has already been filled")

        attempt_key = str(role_id) + "_" + sender
        if attempt_key in self.attempted and int(self.attempted[attempt_key]) == 1:
            raise Exception("You have already submitted a candidacy for this role")

        self.attempted[attempt_key] = u256(1)

        title       = role.title
        job_desc    = role.job_description
        candidacy_id = self.candidacy_count

        def nondet() -> str:
            prompt = f"""You are HireBounty, an AI hiring evaluator on a decentralized blockchain.
A candidate has submitted their CV against a specific posted role. Your job is to
independently and rigorously assess whether the candidate's REAL, ACTUAL skills,
experience, and education genuinely satisfy the role's core requirements.

Do NOT be lenient. Do NOT approve a candidate just because their CV mentions
similar keywords. The candidate must demonstrably meet the substantive requirements
of the job description, not merely echo its language.

ROLE TITLE: {title}

JOB DESCRIPTION:
{job_desc}

CANDIDATE CV:
{cv_text}

Return ONLY a valid JSON object - no markdown, no backticks, no preamble:

{{
  "verdict":        "<exactly one of: MEETS_BAR, DOES_NOT_MEET_BAR>",
  "match_summary":  "<1-2 sentence honest assessment of overall fit>",
  "skills_match":   "<specific skills that do or do not align, be concrete>",
  "gap_analysis":   "<concrete gaps between CV and job requirements, or 'none identified' if genuinely strong fit>",
  "confidence":     "<exactly one of: HIGH, MEDIUM, LOW>"
}}"""

            raw = gl.nondet.exec_prompt(prompt)
            raw = raw.replace("```json", "").replace("```", "").strip()

            try:
                parsed = json.loads(raw)
                required = ["verdict", "match_summary", "skills_match", "gap_analysis", "confidence"]
                for k in required:
                    if k not in parsed or not parsed[k]:
                        parsed[k] = "not available"
                if parsed.get("verdict") not in ["MEETS_BAR", "DOES_NOT_MEET_BAR"]:
                    parsed["verdict"] = "DOES_NOT_MEET_BAR"  # fail-safe: default to no payout
                if parsed.get("confidence") not in ["HIGH", "MEDIUM", "LOW"]:
                    parsed["confidence"] = "LOW"
            except Exception:
                parsed = {
                    "verdict":       "DOES_NOT_MEET_BAR",  # fail-safe on parse error
                    "match_summary": "Evaluation encountered an error.",
                    "skills_match":  "N/A",
                    "gap_analysis":  "Please resubmit.",
                    "confidence":    "LOW",
                }

            return json.dumps(parsed, sort_keys=True)

        result_str = gl.eq_principle.prompt_non_comparative(
            nondet,
            task=(
                "Independently evaluate whether a candidate's CV genuinely satisfies the "
                "substantive requirements of a job description, and reach a hiring-bar verdict."
            ),
            criteria=(
                "Must return valid JSON with all 5 keys: verdict, match_summary, skills_match, "
                "gap_analysis, confidence. verdict must be exactly MEETS_BAR or DOES_NOT_MEET_BAR. "
                "confidence must be exactly HIGH, MEDIUM, or LOW. "
                "Validators must independently judge whether the candidate's REAL, DEMONSTRATED "
                "skills, experience, and education substantively satisfy the job description's "
                "core requirements - keyword overlap alone is NOT sufficient grounds for MEETS_BAR. "
                "A candidate must not be approved unless their actual qualifications genuinely "
                "match what the role explicitly requires. Wording in the free-text fields need not "
                "match exactly between validators, but the verdict itself must reflect a substantive, "
                "well-reasoned assessment of fit, not merely correct JSON structure."
            ),
        )

        try:
            s = result_str.strip() if isinstance(result_str, str) else json.dumps(result_str)
            # Defensive extraction: pull out the JSON object even if
            # prompt_non_comparative's return has any wrapping/prefix text
            start = s.find('{')
            end = s.rfind('}')
            if start != -1 and end != -1:
                s = s[start:end + 1]
            result = json.loads(s)
        except Exception:
            result = {
                "verdict":       "DOES_NOT_MEET_BAR",
                "match_summary": "Consensus parsing error.",
                "skills_match":  "N/A",
                "gap_analysis":  "N/A",
                "confidence":    "LOW",
            }

        verdict = str(result.get("verdict", "DOES_NOT_MEET_BAR"))
        if verdict not in ["MEETS_BAR", "DOES_NOT_MEET_BAR"]:
            verdict = "DOES_NOT_MEET_BAR"

        record = CandidacyRecord(
            id             = candidacy_id,
            role_id        = key,
            candidate      = sender,
            cv_text        = cv_text,
            verdict        = verdict,
            match_summary  = str(result.get("match_summary", "")),
            skills_match   = str(result.get("skills_match", "")),
            gap_analysis   = str(result.get("gap_analysis", "")),
            confidence     = str(result.get("confidence", "LOW")),
        )

        self.candidacies[candidacy_id] = record
        self.candidacy_count = u256(int(self.candidacy_count) + 1)

        # ── The stakes-based payout gate ──────────────────────────────
        # Only if the AI consensus verdict is MEETS_BAR does real value move.
        if verdict == "MEETS_BAR" and int(role.bounty_claimed) == 0:
            role.bounty_claimed = u256(1)
            role.status         = "FILLED"
            self.roles[key] = role

            current_owed = int(self.withdrawable.get(sender, u256(0)))
            self.withdrawable[sender] = u256(current_owed + int(role.bounty_amount))

    # ── WRITE: Candidate withdraws their earned bounty ─────────────────

    @gl.public.write
    def withdraw_bounty(self) -> None:
        sender = str(gl.message.sender_address)

        owed = int(self.withdrawable.get(sender, u256(0)))
        if owed <= 0:
            raise Exception("Nothing to withdraw")

        self.withdrawable[sender] = u256(0)

        # Correct GenLayer native GEN transfer API (confirmed from official docs):
        # gl.emit_transfer() sends value to other contracts or EOAs.
        gl.emit_transfer(Address(sender), owed)

    # ── VIEWS ─────────────────────────────────────────────────────────

    @gl.public.view
    def get_withdrawable_balance(self, address: str) -> int:
        return int(self.withdrawable.get(address, u256(0)))

    @gl.public.view
    def get_role(self, id: int) -> typing.Any:
        key = u256(id)
        if key not in self.roles:
            return None
        r = self.roles[key]
        return {
            "id":              int(r.id),
            "employer":        r.employer,
            "title":           r.title,
            "job_description": r.job_description,
            "bounty_amount":   int(r.bounty_amount),
            "bounty_claimed":  int(r.bounty_claimed),
            "status":          r.status,
        }

    @gl.public.view
    def get_all_roles(self) -> typing.Any:
        results = []
        for i in range(int(self.role_count)):
            key = u256(i)
            if key in self.roles:
                r = self.roles[key]
                results.append({
                    "id":              int(r.id),
                    "employer":        r.employer,
                    "title":           r.title,
                    "job_description": r.job_description,
                    "bounty_amount":   int(r.bounty_amount),
                    "bounty_claimed":  int(r.bounty_claimed),
                    "status":          r.status,
                })
        return results

    @gl.public.view
    def get_role_count(self) -> int:
        return int(self.role_count)

    @gl.public.view
    def get_candidacy(self, id: int) -> typing.Any:
        key = u256(id)
        if key not in self.candidacies:
            return None
        c = self.candidacies[key]
        return {
            "id":            int(c.id),
            "role_id":       int(c.role_id),
            "candidate":     c.candidate,
            "cv_text":       c.cv_text,
            "verdict":       c.verdict,
            "match_summary": c.match_summary,
            "skills_match":  c.skills_match,
            "gap_analysis":  c.gap_analysis,
            "confidence":    c.confidence,
        }

    @gl.public.view
    def get_all_candidacies_for_role(self, role_id: int) -> typing.Any:
        results = []
        for i in range(int(self.candidacy_count)):
            key = u256(i)
            if key in self.candidacies:
                c = self.candidacies[key]
                if int(c.role_id) == role_id:
                    results.append({
                        "id":            int(c.id),
                        "role_id":       int(c.role_id),
                        "candidate":     c.candidate,
                        "verdict":       c.verdict,
                        "match_summary": c.match_summary,
                        "skills_match":  c.skills_match,
                        "gap_analysis":  c.gap_analysis,
                        "confidence":    c.confidence,
                    })
        return results

    @gl.public.view
    def get_candidacy_count(self) -> int:
        return int(self.candidacy_count)
