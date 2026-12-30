from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import FireExtinguisher

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "capacity_kg": "capacity_kg",
    "agent_type": "agent_type",
    "next_refill_date": "next_refill_date",
    "pressure_ok": "pressure_ok",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "agent_type",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = FireExtinguisher.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in FireExtinguisher.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    pressure_ok = params.get("pressure_ok", "")
    if pressure_ok in ("yes", "no"):
        queryset = queryset.filter(pressure_ok=pressure_ok == "yes")
    capacity_kg_from = parse_number(params.get("capacity_kg_from", ""))
    if capacity_kg_from is not None:
        queryset = queryset.filter(capacity_kg__gte=capacity_kg_from)
    capacity_kg_to = parse_number(params.get("capacity_kg_to", ""))
    if capacity_kg_to is not None:
        queryset = queryset.filter(capacity_kg__lte=capacity_kg_to)
    next_refill_date_from = parse_day(params.get("next_refill_date_from", ""))
    if next_refill_date_from is not None:
        queryset = queryset.filter(next_refill_date__gte=next_refill_date_from)
    next_refill_date_to = parse_day(params.get("next_refill_date_to", ""))
    if next_refill_date_to is not None:
        queryset = queryset.filter(next_refill_date__lte=next_refill_date_to)
    priority_rank_from = parse_whole(params.get("priority_rank_from", ""))
    if priority_rank_from is not None:
        queryset = queryset.filter(priority_rank__gte=priority_rank_from)
    priority_rank_to = parse_whole(params.get("priority_rank_to", ""))
    if priority_rank_to is not None:
        queryset = queryset.filter(priority_rank__lte=priority_rank_to)
    review_on_from = parse_day(params.get("review_on_from", ""))
    if review_on_from is not None:
        queryset = queryset.filter(review_on__gte=review_on_from)
    review_on_to = parse_day(params.get("review_on_to", ""))
    if review_on_to is not None:
        queryset = queryset.filter(review_on__lte=review_on_to)
    sort = params.get("sort", "")
    descending = sort.startswith("-")
    column = SORT_FIELDS.get(sort.lstrip("-"))
    if column:
        queryset = queryset.order_by(f"-{column}" if descending else column, "-id")
    return queryset
