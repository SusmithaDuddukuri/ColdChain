from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import TrainingSession

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "session_date": "session_date",
    "trainer_name": "trainer_name",
    "seat_count": "seat_count",
    "online": "online",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "trainer_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = TrainingSession.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in TrainingSession.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    online = params.get("online", "")
    if online in ("yes", "no"):
        queryset = queryset.filter(online=online == "yes")
    session_date_from = parse_day(params.get("session_date_from", ""))
    if session_date_from is not None:
        queryset = queryset.filter(session_date__gte=session_date_from)
    session_date_to = parse_day(params.get("session_date_to", ""))
    if session_date_to is not None:
        queryset = queryset.filter(session_date__lte=session_date_to)
    seat_count_from = parse_whole(params.get("seat_count_from", ""))
    if seat_count_from is not None:
        queryset = queryset.filter(seat_count__gte=seat_count_from)
    seat_count_to = parse_whole(params.get("seat_count_to", ""))
    if seat_count_to is not None:
        queryset = queryset.filter(seat_count__lte=seat_count_to)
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
