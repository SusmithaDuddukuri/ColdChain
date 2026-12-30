from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import GuardPost

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "guard_count": "guard_count",
    "shift_hours": "shift_hours",
    "armed": "armed",
    "camera_count": "camera_count",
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
    queryset = GuardPost.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in GuardPost.Status.values:
        queryset = queryset.filter(status=status)
    armed = params.get("armed", "")
    if armed in ("yes", "no"):
        queryset = queryset.filter(armed=armed == "yes")
    guard_count_from = parse_whole(params.get("guard_count_from", ""))
    if guard_count_from is not None:
        queryset = queryset.filter(guard_count__gte=guard_count_from)
    guard_count_to = parse_whole(params.get("guard_count_to", ""))
    if guard_count_to is not None:
        queryset = queryset.filter(guard_count__lte=guard_count_to)
    shift_hours_from = parse_whole(params.get("shift_hours_from", ""))
    if shift_hours_from is not None:
        queryset = queryset.filter(shift_hours__gte=shift_hours_from)
    shift_hours_to = parse_whole(params.get("shift_hours_to", ""))
    if shift_hours_to is not None:
        queryset = queryset.filter(shift_hours__lte=shift_hours_to)
    camera_count_from = parse_whole(params.get("camera_count_from", ""))
    if camera_count_from is not None:
        queryset = queryset.filter(camera_count__gte=camera_count_from)
    camera_count_to = parse_whole(params.get("camera_count_to", ""))
    if camera_count_to is not None:
        queryset = queryset.filter(camera_count__lte=camera_count_to)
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
