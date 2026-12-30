from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import CycleCount

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "expected_qty": "expected_qty",
    "counted_qty": "counted_qty",
    "variance_qty": "variance_qty",
    "counted_by": "counted_by",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "counted_by",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = CycleCount.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in CycleCount.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    expected_qty_from = parse_whole(params.get("expected_qty_from", ""))
    if expected_qty_from is not None:
        queryset = queryset.filter(expected_qty__gte=expected_qty_from)
    expected_qty_to = parse_whole(params.get("expected_qty_to", ""))
    if expected_qty_to is not None:
        queryset = queryset.filter(expected_qty__lte=expected_qty_to)
    counted_qty_from = parse_whole(params.get("counted_qty_from", ""))
    if counted_qty_from is not None:
        queryset = queryset.filter(counted_qty__gte=counted_qty_from)
    counted_qty_to = parse_whole(params.get("counted_qty_to", ""))
    if counted_qty_to is not None:
        queryset = queryset.filter(counted_qty__lte=counted_qty_to)
    variance_qty_from = parse_whole(params.get("variance_qty_from", ""))
    if variance_qty_from is not None:
        queryset = queryset.filter(variance_qty__gte=variance_qty_from)
    variance_qty_to = parse_whole(params.get("variance_qty_to", ""))
    if variance_qty_to is not None:
        queryset = queryset.filter(variance_qty__lte=variance_qty_to)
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
