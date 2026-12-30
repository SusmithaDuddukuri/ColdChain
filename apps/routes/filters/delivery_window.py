from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DeliveryWindow

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "opens_hour": "opens_hour",
    "closes_hour": "closes_hour",
    "weekday_name": "weekday_name",
    "strict": "strict",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "weekday_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DeliveryWindow.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DeliveryWindow.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    strict = params.get("strict", "")
    if strict in ("yes", "no"):
        queryset = queryset.filter(strict=strict == "yes")
    opens_hour_from = parse_whole(params.get("opens_hour_from", ""))
    if opens_hour_from is not None:
        queryset = queryset.filter(opens_hour__gte=opens_hour_from)
    opens_hour_to = parse_whole(params.get("opens_hour_to", ""))
    if opens_hour_to is not None:
        queryset = queryset.filter(opens_hour__lte=opens_hour_to)
    closes_hour_from = parse_whole(params.get("closes_hour_from", ""))
    if closes_hour_from is not None:
        queryset = queryset.filter(closes_hour__gte=closes_hour_from)
    closes_hour_to = parse_whole(params.get("closes_hour_to", ""))
    if closes_hour_to is not None:
        queryset = queryset.filter(closes_hour__lte=closes_hour_to)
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
