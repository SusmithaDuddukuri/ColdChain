from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ExpiryAlert

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "days_left": "days_left",
    "affected_qty": "affected_qty",
    "action_taken": "action_taken",
    "disposal_needed": "disposal_needed",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "action_taken",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ExpiryAlert.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ExpiryAlert.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    disposal_needed = params.get("disposal_needed", "")
    if disposal_needed in ("yes", "no"):
        queryset = queryset.filter(disposal_needed=disposal_needed == "yes")
    days_left_from = parse_whole(params.get("days_left_from", ""))
    if days_left_from is not None:
        queryset = queryset.filter(days_left__gte=days_left_from)
    days_left_to = parse_whole(params.get("days_left_to", ""))
    if days_left_to is not None:
        queryset = queryset.filter(days_left__lte=days_left_to)
    affected_qty_from = parse_whole(params.get("affected_qty_from", ""))
    if affected_qty_from is not None:
        queryset = queryset.filter(affected_qty__gte=affected_qty_from)
    affected_qty_to = parse_whole(params.get("affected_qty_to", ""))
    if affected_qty_to is not None:
        queryset = queryset.filter(affected_qty__lte=affected_qty_to)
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
