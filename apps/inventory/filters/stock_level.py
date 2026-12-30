from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import StockLevel

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "on_hand_qty": "on_hand_qty",
    "reserved_qty": "reserved_qty",
    "reorder_qty": "reorder_qty",
    "bin_code": "bin_code",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "bin_code",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = StockLevel.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in StockLevel.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    on_hand_qty_from = parse_whole(params.get("on_hand_qty_from", ""))
    if on_hand_qty_from is not None:
        queryset = queryset.filter(on_hand_qty__gte=on_hand_qty_from)
    on_hand_qty_to = parse_whole(params.get("on_hand_qty_to", ""))
    if on_hand_qty_to is not None:
        queryset = queryset.filter(on_hand_qty__lte=on_hand_qty_to)
    reserved_qty_from = parse_whole(params.get("reserved_qty_from", ""))
    if reserved_qty_from is not None:
        queryset = queryset.filter(reserved_qty__gte=reserved_qty_from)
    reserved_qty_to = parse_whole(params.get("reserved_qty_to", ""))
    if reserved_qty_to is not None:
        queryset = queryset.filter(reserved_qty__lte=reserved_qty_to)
    reorder_qty_from = parse_whole(params.get("reorder_qty_from", ""))
    if reorder_qty_from is not None:
        queryset = queryset.filter(reorder_qty__gte=reorder_qty_from)
    reorder_qty_to = parse_whole(params.get("reorder_qty_to", ""))
    if reorder_qty_to is not None:
        queryset = queryset.filter(reorder_qty__lte=reorder_qty_to)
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
