from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DoorOpenEvent

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "open_seconds": "open_seconds",
    "temp_rise_c": "temp_rise_c",
    "door_label": "door_label",
    "authorised": "authorised",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "door_label",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DoorOpenEvent.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DoorOpenEvent.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    authorised = params.get("authorised", "")
    if authorised in ("yes", "no"):
        queryset = queryset.filter(authorised=authorised == "yes")
    open_seconds_from = parse_whole(params.get("open_seconds_from", ""))
    if open_seconds_from is not None:
        queryset = queryset.filter(open_seconds__gte=open_seconds_from)
    open_seconds_to = parse_whole(params.get("open_seconds_to", ""))
    if open_seconds_to is not None:
        queryset = queryset.filter(open_seconds__lte=open_seconds_to)
    temp_rise_c_from = parse_number(params.get("temp_rise_c_from", ""))
    if temp_rise_c_from is not None:
        queryset = queryset.filter(temp_rise_c__gte=temp_rise_c_from)
    temp_rise_c_to = parse_number(params.get("temp_rise_c_to", ""))
    if temp_rise_c_to is not None:
        queryset = queryset.filter(temp_rise_c__lte=temp_rise_c_to)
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
