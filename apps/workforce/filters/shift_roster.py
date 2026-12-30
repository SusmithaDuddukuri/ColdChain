from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ShiftRoster

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "shift_date": "shift_date",
    "start_hour": "start_hour",
    "end_hour": "end_hour",
    "site_name": "site_name",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "site_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ShiftRoster.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ShiftRoster.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    shift_date_from = parse_day(params.get("shift_date_from", ""))
    if shift_date_from is not None:
        queryset = queryset.filter(shift_date__gte=shift_date_from)
    shift_date_to = parse_day(params.get("shift_date_to", ""))
    if shift_date_to is not None:
        queryset = queryset.filter(shift_date__lte=shift_date_to)
    start_hour_from = parse_whole(params.get("start_hour_from", ""))
    if start_hour_from is not None:
        queryset = queryset.filter(start_hour__gte=start_hour_from)
    start_hour_to = parse_whole(params.get("start_hour_to", ""))
    if start_hour_to is not None:
        queryset = queryset.filter(start_hour__lte=start_hour_to)
    end_hour_from = parse_whole(params.get("end_hour_from", ""))
    if end_hour_from is not None:
        queryset = queryset.filter(end_hour__gte=end_hour_from)
    end_hour_to = parse_whole(params.get("end_hour_to", ""))
    if end_hour_to is not None:
        queryset = queryset.filter(end_hour__lte=end_hour_to)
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
