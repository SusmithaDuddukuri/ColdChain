from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import AlertRule

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "threshold_c": "threshold_c",
    "delay_minutes": "delay_minutes",
    "notify_email": "notify_email",
    "escalate": "escalate",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "notify_email",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = AlertRule.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in AlertRule.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    escalate = params.get("escalate", "")
    if escalate in ("yes", "no"):
        queryset = queryset.filter(escalate=escalate == "yes")
    threshold_c_from = parse_number(params.get("threshold_c_from", ""))
    if threshold_c_from is not None:
        queryset = queryset.filter(threshold_c__gte=threshold_c_from)
    threshold_c_to = parse_number(params.get("threshold_c_to", ""))
    if threshold_c_to is not None:
        queryset = queryset.filter(threshold_c__lte=threshold_c_to)
    delay_minutes_from = parse_whole(params.get("delay_minutes_from", ""))
    if delay_minutes_from is not None:
        queryset = queryset.filter(delay_minutes__gte=delay_minutes_from)
    delay_minutes_to = parse_whole(params.get("delay_minutes_to", ""))
    if delay_minutes_to is not None:
        queryset = queryset.filter(delay_minutes__lte=delay_minutes_to)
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
