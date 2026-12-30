from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import StorageCharge

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "pallet_days": "pallet_days",
    "rate_inr": "rate_inr",
    "total_inr": "total_inr",
    "billing_month": "billing_month",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "billing_month",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = StorageCharge.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in StorageCharge.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    pallet_days_from = parse_whole(params.get("pallet_days_from", ""))
    if pallet_days_from is not None:
        queryset = queryset.filter(pallet_days__gte=pallet_days_from)
    pallet_days_to = parse_whole(params.get("pallet_days_to", ""))
    if pallet_days_to is not None:
        queryset = queryset.filter(pallet_days__lte=pallet_days_to)
    rate_inr_from = parse_number(params.get("rate_inr_from", ""))
    if rate_inr_from is not None:
        queryset = queryset.filter(rate_inr__gte=rate_inr_from)
    rate_inr_to = parse_number(params.get("rate_inr_to", ""))
    if rate_inr_to is not None:
        queryset = queryset.filter(rate_inr__lte=rate_inr_to)
    total_inr_from = parse_number(params.get("total_inr_from", ""))
    if total_inr_from is not None:
        queryset = queryset.filter(total_inr__gte=total_inr_from)
    total_inr_to = parse_number(params.get("total_inr_to", ""))
    if total_inr_to is not None:
        queryset = queryset.filter(total_inr__lte=total_inr_to)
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
