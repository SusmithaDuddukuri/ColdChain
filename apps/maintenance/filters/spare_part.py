from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SparePart

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "part_number": "part_number",
    "unit_cost_inr": "unit_cost_inr",
    "stock_qty": "stock_qty",
    "critical": "critical",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "part_number",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SparePart.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SparePart.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    critical = params.get("critical", "")
    if critical in ("yes", "no"):
        queryset = queryset.filter(critical=critical == "yes")
    unit_cost_inr_from = parse_number(params.get("unit_cost_inr_from", ""))
    if unit_cost_inr_from is not None:
        queryset = queryset.filter(unit_cost_inr__gte=unit_cost_inr_from)
    unit_cost_inr_to = parse_number(params.get("unit_cost_inr_to", ""))
    if unit_cost_inr_to is not None:
        queryset = queryset.filter(unit_cost_inr__lte=unit_cost_inr_to)
    stock_qty_from = parse_whole(params.get("stock_qty_from", ""))
    if stock_qty_from is not None:
        queryset = queryset.filter(stock_qty__gte=stock_qty_from)
    stock_qty_to = parse_whole(params.get("stock_qty_to", ""))
    if stock_qty_to is not None:
        queryset = queryset.filter(stock_qty__lte=stock_qty_to)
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
