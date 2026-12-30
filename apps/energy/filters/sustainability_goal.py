from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SustainabilityGoal

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "target_percent": "target_percent",
    "achieved_percent": "achieved_percent",
    "target_date": "target_date",
    "sponsor_name": "sponsor_name",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "sponsor_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SustainabilityGoal.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SustainabilityGoal.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    target_percent_from = parse_whole(params.get("target_percent_from", ""))
    if target_percent_from is not None:
        queryset = queryset.filter(target_percent__gte=target_percent_from)
    target_percent_to = parse_whole(params.get("target_percent_to", ""))
    if target_percent_to is not None:
        queryset = queryset.filter(target_percent__lte=target_percent_to)
    achieved_percent_from = parse_whole(params.get("achieved_percent_from", ""))
    if achieved_percent_from is not None:
        queryset = queryset.filter(achieved_percent__gte=achieved_percent_from)
    achieved_percent_to = parse_whole(params.get("achieved_percent_to", ""))
    if achieved_percent_to is not None:
        queryset = queryset.filter(achieved_percent__lte=achieved_percent_to)
    target_date_from = parse_day(params.get("target_date_from", ""))
    if target_date_from is not None:
        queryset = queryset.filter(target_date__gte=target_date_from)
    target_date_to = parse_day(params.get("target_date_to", ""))
    if target_date_to is not None:
        queryset = queryset.filter(target_date__lte=target_date_to)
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
