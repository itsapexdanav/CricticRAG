"""Blinded evaluation never imports the correction module or reads action labels."""
from critic.verification import verify_claims


def evaluate_claims(client, draft, claims):
    public_claims = [{"claim_id": c["claim_id"], "text": c["text"]} for c in claims]
    return verify_claims(client, draft.question, draft.evidence, public_claims, independent=True)
