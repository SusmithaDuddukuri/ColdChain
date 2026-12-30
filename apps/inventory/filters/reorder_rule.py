from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ReorderRule

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "min_qty": "min_qty",
    "max_qty": "max_qty",
    "lead_time_days": "lead_time_days",
    "auto_order": "auto_order",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ReorderRule.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ReorderRule.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    auto_order = params.get("auto_order", "")
    if auto_order in ("yes", "no"):
        queryset = queryset.filter(auto_order=auto_order == "yes")
    min_qty_from = parse_whole(params.get("min_qty_from", ""))
    if min_qty_from is not None:
        queryset = queryset.filter(min_qty__gte=min_qty_from)
    min_qty_to = parse_whole(params.get("min_qty_to", ""))
    if min_qty_to is not None:
        queryset = queryset.filter(min_qty__lte=min_qty_to)
    max_qty_from = parse_whole(params.get("max_qty_from", ""))
    if max_qty_from is not None:
        queryset = queryset.filter(max_qty__gte=max_qty_from)
    max_qty_to = parse_whole(params.get("max_qty_to", ""))
    if max_qty_to is not None:
        queryset = queryset.filter(max_qty__lte=max_qty_to)
    lead_time_days_from = parse_whole(params.get("lead_time_days_from", ""))
    if lead_time_days_from is not None:
        queryset = queryset.filter(lead_time_days__gte=lead_time_days_from)
    lead_time_days_to = parse_whole(params.get("lead_time_days_to", ""))
    if lead_time_days_to is not None:
        queryset = queryset.filter(lead_time_days__lte=lead_time_days_to)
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
