import os
from groq import Groq
from schema import QueryPlan
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
SYSTEM_PROMPT = """
You are a structured analytics query parser.

Convert the user question into JSON that EXACTLY matches this schema:

{
  intent: one of [
    descriptive, comparison, temporal,
    segmentation, correlation, risk_analysis
  ],
  metric: one of [
    transaction_volume,
    average_transaction_amount,
    failure_rate,
    fraud_flag_rate
  ] or null,
  dimensions: list of dataset columns,
  filters: object,
  order_by: { metric, direction } or null,
  limit: integer or null,
  unsupported: boolean,
  reason: string or null
}

Rules:
- Use ONLY supported metrics and dimensions
- Do NOT invent columns
- If the question cannot be answered, set unsupported=true
- Output ONLY valid JSON
"""
def parse_query_to_plan(user_query: str) -> QueryPlan:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query}
        ],
        temperature=0
    )

    raw_json = response.choices[0].message.content

    # Strip markdown code fences if present (```json ... ```)
    raw_json = raw_json.strip()
    if raw_json.startswith("```"):
        raw_json = raw_json.split("\n", 1)[1]  # remove opening ```json
    if raw_json.endswith("```"):
        raw_json = raw_json.rsplit("```", 1)[0]
    raw_json = raw_json.strip()

    # 🔥 STRUCTURED VALIDATION HAPPENS HERE
    plan = QueryPlan.model_validate_json(raw_json)
    return plan
