from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ReturnShipment

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "return_reason": "return_reason",
    "quantity": "quantity",
    "restockable": "restockable",
    "credit_inr": "credit_inr",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "return_reason",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ReturnShipment.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ReturnShipment.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    restockable = params.get("restockable", "")
    if restockable in ("yes", "no"):
        queryset = queryset.filter(restockable=restockable == "yes")
    quantity_from = parse_whole(params.get("quantity_from", ""))
    if quantity_from is not None:
        queryset = queryset.filter(quantity__gte=quantity_from)
    quantity_to = parse_whole(params.get("quantity_to", ""))
    if quantity_to is not None:
        queryset = queryset.filter(quantity__lte=quantity_to)
    credit_inr_from = parse_number(params.get("credit_inr_from", ""))
    if credit_inr_from is not None:
        queryset = queryset.filter(credit_inr__gte=credit_inr_from)
    credit_inr_to = parse_number(params.get("credit_inr_to", ""))
    if credit_inr_to is not None:
        queryset = queryset.filter(credit_inr__lte=credit_inr_to)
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
