from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DeliveryProof

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "receiver_name": "receiver_name",
    "delivered_temp_c": "delivered_temp_c",
    "signature_taken": "signature_taken",
    "delivery_date": "delivery_date",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "receiver_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DeliveryProof.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DeliveryProof.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    signature_taken = params.get("signature_taken", "")
    if signature_taken in ("yes", "no"):
        queryset = queryset.filter(signature_taken=signature_taken == "yes")
    delivered_temp_c_from = parse_number(params.get("delivered_temp_c_from", ""))
    if delivered_temp_c_from is not None:
        queryset = queryset.filter(delivered_temp_c__gte=delivered_temp_c_from)
    delivered_temp_c_to = parse_number(params.get("delivered_temp_c_to", ""))
    if delivered_temp_c_to is not None:
        queryset = queryset.filter(delivered_temp_c__lte=delivered_temp_c_to)
    delivery_date_from = parse_day(params.get("delivery_date_from", ""))
    if delivery_date_from is not None:
        queryset = queryset.filter(delivery_date__gte=delivery_date_from)
    delivery_date_to = parse_day(params.get("delivery_date_to", ""))
    if delivery_date_to is not None:
        queryset = queryset.filter(delivery_date__lte=delivery_date_to)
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
