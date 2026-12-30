from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import MeanKineticReport

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "mkt_value_c": "mkt_value_c",
    "period_days": "period_days",
    "reading_count": "reading_count",
    "acceptable": "acceptable",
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
    queryset = MeanKineticReport.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in MeanKineticReport.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    acceptable = params.get("acceptable", "")
    if acceptable in ("yes", "no"):
        queryset = queryset.filter(acceptable=acceptable == "yes")
    mkt_value_c_from = parse_number(params.get("mkt_value_c_from", ""))
    if mkt_value_c_from is not None:
        queryset = queryset.filter(mkt_value_c__gte=mkt_value_c_from)
    mkt_value_c_to = parse_number(params.get("mkt_value_c_to", ""))
    if mkt_value_c_to is not None:
        queryset = queryset.filter(mkt_value_c__lte=mkt_value_c_to)
    period_days_from = parse_whole(params.get("period_days_from", ""))
    if period_days_from is not None:
        queryset = queryset.filter(period_days__gte=period_days_from)
    period_days_to = parse_whole(params.get("period_days_to", ""))
    if period_days_to is not None:
        queryset = queryset.filter(period_days__lte=period_days_to)
    reading_count_from = parse_whole(params.get("reading_count_from", ""))
    if reading_count_from is not None:
        queryset = queryset.filter(reading_count__gte=reading_count_from)
    reading_count_to = parse_whole(params.get("reading_count_to", ""))
    if reading_count_to is not None:
        queryset = queryset.filter(reading_count__lte=reading_count_to)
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
