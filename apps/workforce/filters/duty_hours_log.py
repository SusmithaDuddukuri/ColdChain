from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DutyHoursLog

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "driver_ref": "driver_ref",
    "driving_hours": "driving_hours",
    "rest_hours": "rest_hours",
    "limit_breached": "limit_breached",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "driver_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DutyHoursLog.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DutyHoursLog.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    limit_breached = params.get("limit_breached", "")
    if limit_breached in ("yes", "no"):
        queryset = queryset.filter(limit_breached=limit_breached == "yes")
    driving_hours_from = parse_number(params.get("driving_hours_from", ""))
    if driving_hours_from is not None:
        queryset = queryset.filter(driving_hours__gte=driving_hours_from)
    driving_hours_to = parse_number(params.get("driving_hours_to", ""))
    if driving_hours_to is not None:
        queryset = queryset.filter(driving_hours__lte=driving_hours_to)
    rest_hours_from = parse_number(params.get("rest_hours_from", ""))
    if rest_hours_from is not None:
        queryset = queryset.filter(rest_hours__gte=rest_hours_from)
    rest_hours_to = parse_number(params.get("rest_hours_to", ""))
    if rest_hours_to is not None:
        queryset = queryset.filter(rest_hours__lte=rest_hours_to)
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
