from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SalesLead

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "company_name": "company_name",
    "expected_inr": "expected_inr",
    "probability_percent": "probability_percent",
    "next_call_date": "next_call_date",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "company_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SalesLead.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SalesLead.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    expected_inr_from = parse_number(params.get("expected_inr_from", ""))
    if expected_inr_from is not None:
        queryset = queryset.filter(expected_inr__gte=expected_inr_from)
    expected_inr_to = parse_number(params.get("expected_inr_to", ""))
    if expected_inr_to is not None:
        queryset = queryset.filter(expected_inr__lte=expected_inr_to)
    probability_percent_from = parse_whole(params.get("probability_percent_from", ""))
    if probability_percent_from is not None:
        queryset = queryset.filter(probability_percent__gte=probability_percent_from)
    probability_percent_to = parse_whole(params.get("probability_percent_to", ""))
    if probability_percent_to is not None:
        queryset = queryset.filter(probability_percent__lte=probability_percent_to)
    next_call_date_from = parse_day(params.get("next_call_date_from", ""))
    if next_call_date_from is not None:
        queryset = queryset.filter(next_call_date__gte=next_call_date_from)
    next_call_date_to = parse_day(params.get("next_call_date_to", ""))
    if next_call_date_to is not None:
        queryset = queryset.filter(next_call_date__lte=next_call_date_to)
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
