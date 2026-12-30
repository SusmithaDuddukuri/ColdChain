from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PrecoolingRun

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "entry_temp_c": "entry_temp_c",
    "exit_temp_c": "exit_temp_c",
    "duration_minutes": "duration_minutes",
    "method_name": "method_name",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "method_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = PrecoolingRun.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PrecoolingRun.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    entry_temp_c_from = parse_number(params.get("entry_temp_c_from", ""))
    if entry_temp_c_from is not None:
        queryset = queryset.filter(entry_temp_c__gte=entry_temp_c_from)
    entry_temp_c_to = parse_number(params.get("entry_temp_c_to", ""))
    if entry_temp_c_to is not None:
        queryset = queryset.filter(entry_temp_c__lte=entry_temp_c_to)
    exit_temp_c_from = parse_number(params.get("exit_temp_c_from", ""))
    if exit_temp_c_from is not None:
        queryset = queryset.filter(exit_temp_c__gte=exit_temp_c_from)
    exit_temp_c_to = parse_number(params.get("exit_temp_c_to", ""))
    if exit_temp_c_to is not None:
        queryset = queryset.filter(exit_temp_c__lte=exit_temp_c_to)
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
