from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SupplierQuotation

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "quoted_inr": "quoted_inr",
    "lead_days": "lead_days",
    "valid_until": "valid_until",
    "selected": "selected",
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
    queryset = SupplierQuotation.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SupplierQuotation.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    selected = params.get("selected", "")
    if selected in ("yes", "no"):
        queryset = queryset.filter(selected=selected == "yes")
    quoted_inr_from = parse_number(params.get("quoted_inr_from", ""))
    if quoted_inr_from is not None:
        queryset = queryset.filter(quoted_inr__gte=quoted_inr_from)
    quoted_inr_to = parse_number(params.get("quoted_inr_to", ""))
    if quoted_inr_to is not None:
        queryset = queryset.filter(quoted_inr__lte=quoted_inr_to)
    lead_days_from = parse_whole(params.get("lead_days_from", ""))
    if lead_days_from is not None:
        queryset = queryset.filter(lead_days__gte=lead_days_from)
    lead_days_to = parse_whole(params.get("lead_days_to", ""))
    if lead_days_to is not None:
        queryset = queryset.filter(lead_days__lte=lead_days_to)
    valid_until_from = parse_day(params.get("valid_until_from", ""))
    if valid_until_from is not None:
        queryset = queryset.filter(valid_until__gte=valid_until_from)
    valid_until_to = parse_day(params.get("valid_until_to", ""))
    if valid_until_to is not None:
        queryset = queryset.filter(valid_until__lte=valid_until_to)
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
