"""
grade_companies.py  – Grade each company against two rubrics, return
ONLY {company: score} JSON

pip install --upgrade "openai>=1.94" "pandas" "scipy" "tqdm"
"""

import os, time, json, pandas as pd
from scipy.stats import kendalltau
from openai import OpenAI

# ---------------- CONFIG ----------------
YEAR             = 2010
CSV_PATH         = f"./data/company_answers_{YEAR}_copy.csv"
RUBRIC_YEAR_PATH = f"./data/scored/rubric_{YEAR}.txt"
RUBRIC_ALL_PATH  = f"./data/scored/rubric_all.txt"
OUT_CSV          = f"./data/scored/company_scores_csv_{YEAR}.csv"
MODEL_NAME       = "gpt-4.1"
POLL_INTERVAL_S  = 1.5
# ----------------------------------------

# Supply OPENAI_API_KEY through the environment before running.
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

# ---------- 0. upload CSV ----------
file_obj = client.files.create(
    file=open(CSV_PATH, "rb"),
    purpose="assistants"
)

# ---------- 1. assistant ----------
SYSTEM_INSTR = """
You are a data analyst.

The attached CSV:
  • header row  = questions
  • first col   = company name
  • other cols  = that company’s answers

On every run:
  1. load the CSV into df (pd.read_csv('company_answers_XXXX_copy.csv'))
  2. grade **each company** with the rubric in the user prompt
  3. Return NOTHING but valid JSON mapping company → score, e.g.

     {
       "ACME Corp": 0.83,
       "Globex Inc.": 0.57
     }

Do **not** wrap the JSON in markdown or add explanatory text.
""".strip()

assistant = client.beta.assistants.create(
    name="CSV Insight Bot",
    model=MODEL_NAME,
    instructions=SYSTEM_INSTR,
    tools=[{"type": "code_interpreter"}],
    tool_resources={"code_interpreter": {"file_ids": [file_obj.id]}},
    temperature=0.0
)

# ---------- 2. helper ----------
def run_rubric(rubric: str) -> dict:
    thread = client.beta.threads.create()

    prompt = (
        "Grade every company in the CSV using the rubric below.\n\n"
        f"{rubric}\n\n"
        "Return ONLY the JSON described in the system instructions "
        "(company → score float)."
    )

    client.beta.threads.messages.create(
        thread_id=thread.id, role="user", content=prompt
    )

    run = client.beta.threads.runs.create(
        thread_id=thread.id, assistant_id=assistant.id
    )

    while run.status not in ("completed", "failed", "cancelled"):
        time.sleep(POLL_INTERVAL_S)
        run = client.beta.threads.runs.retrieve(thread_id=thread.id, run_id=run.id)

    if run.status != "completed":
        raise RuntimeError(f"Run ended with status {run.status}")

    msg = client.beta.threads.messages.list(thread_id=thread.id, limit=1).data[0]
    json_text = msg.content[0].text.value
    print(json_text)  # Debug: print the JSON text
    return json.loads(json_text)


# ---------- 3. run both rubrics ----------
rubric_year = open(RUBRIC_YEAR_PATH).read()
rubric_all  = open(RUBRIC_ALL_PATH).read()

scores_year = run_rubric(rubric_year)
scores_all  = run_rubric(rubric_all)

# ---------- 4. merge → DataFrame ----------
df = (
    pd.Series(scores_year, name="Score year rubric")
      .to_frame()
      .join(pd.Series(scores_all, name="Score all rubric"))
      .reset_index()
      .rename(columns={"index": "Company_Name"})
)

# ---------- 5. save + Kendall τ ----------
df.to_csv(OUT_CSV, index=False)
tau, _ = kendalltau(df["Score year rubric"], df["Score all rubric"])

print("Saved:", OUT_CSV)
print(f"Kendall τ (year vs all): {tau:.4f}")
