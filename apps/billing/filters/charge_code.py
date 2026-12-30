from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ChargeCode

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "unit_rate_inr": "unit_rate_inr",
    "tax_percent": "tax_percent",
    "unit_basis": "unit_basis",
    "surcharge": "surcharge",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "unit_basis",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ChargeCode.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ChargeCode.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    surcharge = params.get("surcharge", "")
    if surcharge in ("yes", "no"):
        queryset = queryset.filter(surcharge=surcharge == "yes")
    unit_rate_inr_from = parse_number(params.get("unit_rate_inr_from", ""))
    if unit_rate_inr_from is not None:
        queryset = queryset.filter(unit_rate_inr__gte=unit_rate_inr_from)
    unit_rate_inr_to = parse_number(params.get("unit_rate_inr_to", ""))
    if unit_rate_inr_to is not None:
        queryset = queryset.filter(unit_rate_inr__lte=unit_rate_inr_to)
    tax_percent_from = parse_number(params.get("tax_percent_from", ""))
    if tax_percent_from is not None:
        queryset = queryset.filter(tax_percent__gte=tax_percent_from)
    tax_percent_to = parse_number(params.get("tax_percent_to", ""))
    if tax_percent_to is not None:
        queryset = queryset.filter(tax_percent__lte=tax_percent_to)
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
