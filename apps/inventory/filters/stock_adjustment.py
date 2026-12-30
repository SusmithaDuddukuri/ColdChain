from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import StockAdjustment

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "change_qty": "change_qty",
    "reason_text": "reason_text",
    "approved": "approved",
    "value_inr": "value_inr",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "reason_text",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = StockAdjustment.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in StockAdjustment.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    approved = params.get("approved", "")
    if approved in ("yes", "no"):
        queryset = queryset.filter(approved=approved == "yes")
    change_qty_from = parse_whole(params.get("change_qty_from", ""))
    if change_qty_from is not None:
        queryset = queryset.filter(change_qty__gte=change_qty_from)
    change_qty_to = parse_whole(params.get("change_qty_to", ""))
    if change_qty_to is not None:
        queryset = queryset.filter(change_qty__lte=change_qty_to)
    value_inr_from = parse_number(params.get("value_inr_from", ""))
    if value_inr_from is not None:
        queryset = queryset.filter(value_inr__gte=value_inr_from)
    value_inr_to = parse_number(params.get("value_inr_to", ""))
    if value_inr_to is not None:
        queryset = queryset.filter(value_inr__lte=value_inr_to)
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
