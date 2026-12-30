from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import VehicleInsurance

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "insurer_name": "insurer_name",
    "premium_inr": "premium_inr",
    "expiry_date": "expiry_date",
    "claim_count": "claim_count",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "insurer_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = VehicleInsurance.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in VehicleInsurance.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    premium_inr_from = parse_number(params.get("premium_inr_from", ""))
    if premium_inr_from is not None:
        queryset = queryset.filter(premium_inr__gte=premium_inr_from)
    premium_inr_to = parse_number(params.get("premium_inr_to", ""))
    if premium_inr_to is not None:
        queryset = queryset.filter(premium_inr__lte=premium_inr_to)
    expiry_date_from = parse_day(params.get("expiry_date_from", ""))
    if expiry_date_from is not None:
        queryset = queryset.filter(expiry_date__gte=expiry_date_from)
    expiry_date_to = parse_day(params.get("expiry_date_to", ""))
    if expiry_date_to is not None:
        queryset = queryset.filter(expiry_date__lte=expiry_date_to)
    claim_count_from = parse_whole(params.get("claim_count_from", ""))
    if claim_count_from is not None:
        queryset = queryset.filter(claim_count__gte=claim_count_from)
    claim_count_to = parse_whole(params.get("claim_count_to", ""))
    if claim_count_to is not None:
        queryset = queryset.filter(claim_count__lte=claim_count_to)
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
