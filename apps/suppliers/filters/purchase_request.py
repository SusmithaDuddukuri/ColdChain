from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PurchaseRequest

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "item_name": "item_name",
    "quantity": "quantity",
    "needed_by": "needed_by",
    "estimated_inr": "estimated_inr",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "item_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = PurchaseRequest.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PurchaseRequest.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    quantity_from = parse_whole(params.get("quantity_from", ""))
    if quantity_from is not None:
        queryset = queryset.filter(quantity__gte=quantity_from)
    quantity_to = parse_whole(params.get("quantity_to", ""))
    if quantity_to is not None:
        queryset = queryset.filter(quantity__lte=quantity_to)
    needed_by_from = parse_day(params.get("needed_by_from", ""))
    if needed_by_from is not None:
        queryset = queryset.filter(needed_by__gte=needed_by_from)
    needed_by_to = parse_day(params.get("needed_by_to", ""))
    if needed_by_to is not None:
        queryset = queryset.filter(needed_by__lte=needed_by_to)
    estimated_inr_from = parse_number(params.get("estimated_inr_from", ""))
    if estimated_inr_from is not None:
        queryset = queryset.filter(estimated_inr__gte=estimated_inr_from)
    estimated_inr_to = parse_number(params.get("estimated_inr_to", ""))
    if estimated_inr_to is not None:
        queryset = queryset.filter(estimated_inr__lte=estimated_inr_to)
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
