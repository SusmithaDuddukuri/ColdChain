from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DefrostCycle

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "duration_minutes": "duration_minutes",
    "start_temp_c": "start_temp_c",
    "end_temp_c": "end_temp_c",
    "manual_trigger": "manual_trigger",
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
    queryset = DefrostCycle.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DefrostCycle.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    manual_trigger = params.get("manual_trigger", "")
    if manual_trigger in ("yes", "no"):
        queryset = queryset.filter(manual_trigger=manual_trigger == "yes")
    duration_minutes_from = parse_whole(params.get("duration_minutes_from", ""))
    if duration_minutes_from is not None:
        queryset = queryset.filter(duration_minutes__gte=duration_minutes_from)
    duration_minutes_to = parse_whole(params.get("duration_minutes_to", ""))
    if duration_minutes_to is not None:
        queryset = queryset.filter(duration_minutes__lte=duration_minutes_to)
    start_temp_c_from = parse_number(params.get("start_temp_c_from", ""))
    if start_temp_c_from is not None:
        queryset = queryset.filter(start_temp_c__gte=start_temp_c_from)
    start_temp_c_to = parse_number(params.get("start_temp_c_to", ""))
    if start_temp_c_to is not None:
        queryset = queryset.filter(start_temp_c__lte=start_temp_c_to)
    end_temp_c_from = parse_number(params.get("end_temp_c_from", ""))
    if end_temp_c_from is not None:
        queryset = queryset.filter(end_temp_c__gte=end_temp_c_from)
    end_temp_c_to = parse_number(params.get("end_temp_c_to", ""))
    if end_temp_c_to is not None:
        queryset = queryset.filter(end_temp_c__lte=end_temp_c_to)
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
