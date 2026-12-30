from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PurchaseOrder

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "total_inr": "total_inr",
    "expected_date": "expected_date",
    "line_count": "line_count",
    "advance_paid": "advance_paid",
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
    queryset = PurchaseOrder.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PurchaseOrder.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    advance_paid = params.get("advance_paid", "")
    if advance_paid in ("yes", "no"):
        queryset = queryset.filter(advance_paid=advance_paid == "yes")
    total_inr_from = parse_number(params.get("total_inr_from", ""))
    if total_inr_from is not None:
        queryset = queryset.filter(total_inr__gte=total_inr_from)
    total_inr_to = parse_number(params.get("total_inr_to", ""))
    if total_inr_to is not None:
        queryset = queryset.filter(total_inr__lte=total_inr_to)
    expected_date_from = parse_day(params.get("expected_date_from", ""))
    if expected_date_from is not None:
        queryset = queryset.filter(expected_date__gte=expected_date_from)
    expected_date_to = parse_day(params.get("expected_date_to", ""))
    if expected_date_to is not None:
        queryset = queryset.filter(expected_date__lte=expected_date_to)
    line_count_from = parse_whole(params.get("line_count_from", ""))
    if line_count_from is not None:
        queryset = queryset.filter(line_count__gte=line_count_from)
    line_count_to = parse_whole(params.get("line_count_to", ""))
    if line_count_to is not None:
        queryset = queryset.filter(line_count__lte=line_count_to)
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
