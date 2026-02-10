from schema import QueryPlan, RangeFilter
TABLE_NAME = "transactions"
def metric_sql(metric: str) -> str:
    if metric == "transaction_volume":
        return "COUNT(*) AS transaction_volume"

    if metric == "average_transaction_amount":
        return "AVG(amount_inr) AS average_transaction_amount"

    if metric == "failure_rate":
        return """
        SUM(CASE WHEN transaction_status = 'FAILED' THEN 1 ELSE 0 END)::FLOAT
        / COUNT(*) AS failure_rate
        """

    if metric == "fraud_flag_rate":
        return """
        SUM(fraud_flag)::FLOAT
        / COUNT(*) AS fraud_flag_rate
        """

    raise ValueError(f"Unsupported metric: {metric}")
def build_where_clause(filters: dict) -> str:
    conditions = []

    for column, value in filters.items():
        if isinstance(value, RangeFilter):
            start, end = value.between
            conditions.append(f"{column} BETWEEN {start} AND {end}")

        elif isinstance(value, list):
            escaped = ", ".join(f"'{v}'" if isinstance(v, str) else str(v) for v in value)
            conditions.append(f"{column} IN ({escaped})")

        elif isinstance(value, int):
            conditions.append(f"{column} = {value}")

        else:  # string
            conditions.append(f"{column} = '{value}'")

    if not conditions:
        return ""

    return "WHERE " + " AND ".join(conditions)
def generate_sql(plan: QueryPlan) -> str:
    if plan.unsupported:
        raise ValueError("Cannot generate SQL for unsupported query")

    select_parts = []
    group_by_parts = plan.dimensions

    # GROUP BY columns
    if group_by_parts:
        select_parts.extend(group_by_parts)

    # Metric
    if plan.metric:
        select_parts.append(metric_sql(plan.metric))

    select_clause = "SELECT " + ", ".join(select_parts)
    from_clause = f"FROM {TABLE_NAME}"
    where_clause = build_where_clause(plan.filters)

    group_by_clause = ""
    if group_by_parts:
        group_by_clause = "GROUP BY " + ", ".join(group_by_parts)

    order_by_clause = ""
    if plan.order_by:
        order_by_clause = (
            f"ORDER BY {plan.order_by.metric} {plan.order_by.direction.upper()}"
        )

    limit_clause = ""
    if plan.limit:
        limit_clause = f"LIMIT {plan.limit}"

    sql = "\n".join(
        part for part in [
            select_clause,
            from_clause,
            where_clause,
            group_by_clause,
            order_by_clause,
            limit_clause
        ] if part
    )

    return sql
