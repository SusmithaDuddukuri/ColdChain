from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import TaxRate

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "rate_percent": "rate_percent",
    "region_name": "region_name",
    "valid_from": "valid_from",
    "inclusive": "inclusive",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "region_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = TaxRate.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in TaxRate.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    inclusive = params.get("inclusive", "")
    if inclusive in ("yes", "no"):
        queryset = queryset.filter(inclusive=inclusive == "yes")
    rate_percent_from = parse_number(params.get("rate_percent_from", ""))
    if rate_percent_from is not None:
        queryset = queryset.filter(rate_percent__gte=rate_percent_from)
    rate_percent_to = parse_number(params.get("rate_percent_to", ""))
    if rate_percent_to is not None:
        queryset = queryset.filter(rate_percent__lte=rate_percent_to)
    valid_from_from = parse_day(params.get("valid_from_from", ""))
    if valid_from_from is not None:
        queryset = queryset.filter(valid_from__gte=valid_from_from)
    valid_from_to = parse_day(params.get("valid_from_to", ""))
    if valid_from_to is not None:
        queryset = queryset.filter(valid_from__lte=valid_from_to)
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
