
import sys
import json
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

sys.path.insert(0, str(BASE))

from contract import clean_for_prompt, build_prompt, parse, check
from mock_llm import mock_extract

df = pd.read_csv(BASE / "data/clean/tickets.csv")
df = df.sort_values("ticket_id").head(300).copy()

texts = df["text"].fillna("").astype(str).tolist()
cleaned = [clean_for_prompt(t) for t in texts]

chars_before = sum(len(t) for t in texts)
chars_after = sum(len(t) for t in cleaned)
reduction = (
    100 * (chars_before - chars_after) / chars_before
    if chars_before else 0
)

with open(OUT / "prompt_cleaning.json", "w") as f:
    json.dump({
        "chars_before": chars_before,
        "chars_after": chars_after,
        "reduction_pct": round(reduction, 2)
    }, f, indent=2)

def extract(ticket_id, text, max_attempts):
    last_failure = ""
    total_prompt_chars = 0

    for attempt in range(1, max_attempts + 1):
        feedback = ""
        if last_failure:
            feedback = "Your previous response was invalid: " + last_failure

        prompt = build_prompt(text, feedback)
        total_prompt_chars += len(prompt)

        try:
            raw = mock_extract(prompt, ticket_id, attempt)
            result = parse(raw)
            problems = check(result)

            if not problems:
                return {
                    "status": "accepted",
                    "attempts": attempt,
                    "failure_reason": "",
                    "issue_type": result["issue_type"],
                    "urgency": result["urgency"],
                    "prompt_chars": total_prompt_chars
                }

            last_failure = "Validation failure: " + "; ".join(problems)

        except ValueError as e:
            last_failure = "Parse failure: " + str(e)

    return {
        "status": "rejected",
        "attempts": max_attempts,
        "failure_reason": last_failure,
        "issue_type": "",
        "urgency": "",
        "prompt_chars": total_prompt_chars
    }

tradeoff = []

for max_attempts in [1, 2, 3]:
    rows = []

    for _, row in df.iterrows():
        text = clean_for_prompt(str(row["text"]))
        result = extract(row["ticket_id"], text, max_attempts)
        rows.append(result)

    accepted = sum(r["status"] == "accepted" for r in rows)
    rejected = len(rows) - accepted
    total_calls = sum(r["attempts"] for r in rows)
    prompt_chars = sum(r["prompt_chars"] for r in rows)

    tradeoff.append({
        "max_attempts": max_attempts,
        "accepted": accepted,
        "rejected": rejected,
        "mean_attempts": total_calls / len(rows),
        "prompt_chars": prompt_chars
    })

tradeoff_df = pd.DataFrame(tradeoff)
tradeoff_df.to_csv(OUT / "extraction_tradeoff.csv", index=False)

results = []

for _, row in df.iterrows():
    text = clean_for_prompt(str(row["text"]))
    result = extract(row["ticket_id"], text, 2)

    results.append({
        "ticket_id": row["ticket_id"],
        "status": result["status"],
        "attempts": result["attempts"],
        "failure_reason": result["failure_reason"],
        "issue_type": result["issue_type"],
        "urgency": result["urgency"]
    })

results_df = pd.DataFrame(results)
results_df.to_csv(OUT / "extraction_results.csv", index=False)

accepted_df = results_df[results_df["status"] == "accepted"]
agreement = 0

category_map = {
    "billing": "billing",
    "router": "technical",
    "roaming": "technical",
    "sim": "technical",
    "cancellation": "cancellation",
    "other": "other"
}

if len(accepted_df):
    original = df.set_index("ticket_id")
    matches = 0

    for _, row in accepted_df.iterrows():
        category = str(original.loc[row["ticket_id"], "category"]).lower()
        expected = "other"

        for key, value in category_map.items():
            if key in category:
                expected = value
                break

        if row["issue_type"] == expected:
            matches += 1

    agreement = matches / len(accepted_df)

with open(OUT / "extraction_quality.json", "w") as f:
    json.dump({
        "accepted": len(accepted_df),
        "issue_type_agreement": round(agreement, 4)
    }, f, indent=2)

print("Part E E1 extraction completed.")
print(tradeoff_df.to_string(index=False))
print("\nAccepted with 2 attempts:", len(accepted_df))
print("Issue type agreement:", round(agreement, 4))
print("\nSaved output files:")
for name in [
    "extraction_tradeoff.csv",
    "extraction_results.csv",
    "prompt_cleaning.json",
    "extraction_quality.json"
]:
    print(OUT / name)
