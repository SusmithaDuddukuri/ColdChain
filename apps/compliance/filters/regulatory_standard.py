from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import RegulatoryStandard

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "authority_name": "authority_name",
    "version_label": "version_label",
    "review_date": "review_date",
    "mandatory": "mandatory",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "authority_name",
    "version_label",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = RegulatoryStandard.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in RegulatoryStandard.Status.values:
        queryset = queryset.filter(status=status)
    mandatory = params.get("mandatory", "")
    if mandatory in ("yes", "no"):
        queryset = queryset.filter(mandatory=mandatory == "yes")
    review_date_from = parse_day(params.get("review_date_from", ""))
    if review_date_from is not None:
        queryset = queryset.filter(review_date__gte=review_date_from)
    review_date_to = parse_day(params.get("review_date_to", ""))
    if review_date_to is not None:
        queryset = queryset.filter(review_date__lte=review_date_to)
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
