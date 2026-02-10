from sql_builder import generate_sql
from schema import QueryPlan

plan = QueryPlan(
    intent="comparison",
    metric="failure_rate",
    dimensions=["merchant_category"],
    filters={
        "transaction_type": "P2M",
        "is_weekend": 1
    },
    order_by={
        "metric": "failure_rate",
        "direction": "desc"
    },
    limit=5
)

sql = generate_sql(plan)
print(sql)
