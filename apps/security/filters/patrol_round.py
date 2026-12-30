from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PatrolRound

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "guard_name": "guard_name",
    "checkpoint_count": "checkpoint_count",
    "missed_count": "missed_count",
    "duration_minutes": "duration_minutes",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "guard_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = PatrolRound.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PatrolRound.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    checkpoint_count_from = parse_whole(params.get("checkpoint_count_from", ""))
    if checkpoint_count_from is not None:
        queryset = queryset.filter(checkpoint_count__gte=checkpoint_count_from)
    checkpoint_count_to = parse_whole(params.get("checkpoint_count_to", ""))
    if checkpoint_count_to is not None:
        queryset = queryset.filter(checkpoint_count__lte=checkpoint_count_to)
    missed_count_from = parse_whole(params.get("missed_count_from", ""))
    if missed_count_from is not None:
        queryset = queryset.filter(missed_count__gte=missed_count_from)
    missed_count_to = parse_whole(params.get("missed_count_to", ""))
    if missed_count_to is not None:
        queryset = queryset.filter(missed_count__lte=missed_count_to)
    duration_minutes_from = parse_whole(params.get("duration_minutes_from", ""))
    if duration_minutes_from is not None:
        queryset = queryset.filter(duration_minutes__gte=duration_minutes_from)
    duration_minutes_to = parse_whole(params.get("duration_minutes_to", ""))
    if duration_minutes_to is not None:
        queryset = queryset.filter(duration_minutes__lte=duration_minutes_to)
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
