from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import NotificationChannel

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "provider_name": "provider_name",
    "sender_id": "sender_id",
    "daily_limit": "daily_limit",
    "enabled": "enabled",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "provider_name",
    "sender_id",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = NotificationChannel.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in NotificationChannel.Status.values:
        queryset = queryset.filter(status=status)
    enabled = params.get("enabled", "")
    if enabled in ("yes", "no"):
        queryset = queryset.filter(enabled=enabled == "yes")
    daily_limit_from = parse_whole(params.get("daily_limit_from", ""))
    if daily_limit_from is not None:
        queryset = queryset.filter(daily_limit__gte=daily_limit_from)
    daily_limit_to = parse_whole(params.get("daily_limit_to", ""))
    if daily_limit_to is not None:
        queryset = queryset.filter(daily_limit__lte=daily_limit_to)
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
