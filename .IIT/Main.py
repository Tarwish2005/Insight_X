from LLM import parse_query_to_plan

query = "Which merchant categories have the highest failure rate on weekends?"

plan = parse_query_to_plan(query)

print(plan)
print(type(plan))
