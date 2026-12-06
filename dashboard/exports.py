import io
import json

import pandas as pd


def jsonl(records):
    return "\n".join(json.dumps(r, ensure_ascii=False, allow_nan=False) for r in records) + "\n"


def csv(records):
    return pd.json_normalize(records).to_csv(index=False).encode("utf-8-sig")


def latex(records):
    return pd.json_normalize(records).to_latex(index=False, escape=True, na_rep="N/A")
