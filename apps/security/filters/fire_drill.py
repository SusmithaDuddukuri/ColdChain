from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import FireDrill

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "evacuation_seconds": "evacuation_seconds",
    "participant_count": "participant_count",
    "coordinator_name": "coordinator_name",
    "satisfactory": "satisfactory",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "coordinator_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = FireDrill.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in FireDrill.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    satisfactory = params.get("satisfactory", "")
    if satisfactory in ("yes", "no"):
        queryset = queryset.filter(satisfactory=satisfactory == "yes")
    evacuation_seconds_from = parse_whole(params.get("evacuation_seconds_from", ""))
    if evacuation_seconds_from is not None:
        queryset = queryset.filter(evacuation_seconds__gte=evacuation_seconds_from)
    evacuation_seconds_to = parse_whole(params.get("evacuation_seconds_to", ""))
    if evacuation_seconds_to is not None:
        queryset = queryset.filter(evacuation_seconds__lte=evacuation_seconds_to)
    participant_count_from = parse_whole(params.get("participant_count_from", ""))
    if participant_count_from is not None:
        queryset = queryset.filter(participant_count__gte=participant_count_from)
    participant_count_to = parse_whole(params.get("participant_count_to", ""))
    if participant_count_to is not None:
        queryset = queryset.filter(participant_count__lte=participant_count_to)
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
