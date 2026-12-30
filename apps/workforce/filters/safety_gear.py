from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SafetyGear

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "item_type": "item_type",
    "size_label": "size_label",
    "stock_qty": "stock_qty",
    "cold_rating_c": "cold_rating_c",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "item_type",
    "size_label",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SafetyGear.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SafetyGear.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    stock_qty_from = parse_whole(params.get("stock_qty_from", ""))
    if stock_qty_from is not None:
        queryset = queryset.filter(stock_qty__gte=stock_qty_from)
    stock_qty_to = parse_whole(params.get("stock_qty_to", ""))
    if stock_qty_to is not None:
        queryset = queryset.filter(stock_qty__lte=stock_qty_to)
    cold_rating_c_from = parse_number(params.get("cold_rating_c_from", ""))
    if cold_rating_c_from is not None:
        queryset = queryset.filter(cold_rating_c__gte=cold_rating_c_from)
    cold_rating_c_to = parse_number(params.get("cold_rating_c_to", ""))
    if cold_rating_c_to is not None:
        queryset = queryset.filter(cold_rating_c__lte=cold_rating_c_to)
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
