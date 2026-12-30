from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ColdRoom

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "target_temp_c": "target_temp_c",
    "volume_m3": "volume_m3",
    "rack_count": "rack_count",
    "door_count": "door_count",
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
    queryset = ColdRoom.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ColdRoom.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    target_temp_c_from = parse_number(params.get("target_temp_c_from", ""))
    if target_temp_c_from is not None:
        queryset = queryset.filter(target_temp_c__gte=target_temp_c_from)
    target_temp_c_to = parse_number(params.get("target_temp_c_to", ""))
    if target_temp_c_to is not None:
        queryset = queryset.filter(target_temp_c__lte=target_temp_c_to)
    volume_m3_from = parse_number(params.get("volume_m3_from", ""))
    if volume_m3_from is not None:
        queryset = queryset.filter(volume_m3__gte=volume_m3_from)
    volume_m3_to = parse_number(params.get("volume_m3_to", ""))
    if volume_m3_to is not None:
        queryset = queryset.filter(volume_m3__lte=volume_m3_to)
    rack_count_from = parse_whole(params.get("rack_count_from", ""))
    if rack_count_from is not None:
        queryset = queryset.filter(rack_count__gte=rack_count_from)
    rack_count_to = parse_whole(params.get("rack_count_to", ""))
    if rack_count_to is not None:
        queryset = queryset.filter(rack_count__lte=rack_count_to)
    door_count_from = parse_whole(params.get("door_count_from", ""))
    if door_count_from is not None:
        queryset = queryset.filter(door_count__gte=door_count_from)
    door_count_to = parse_whole(params.get("door_count_to", ""))
    if door_count_to is not None:
        queryset = queryset.filter(door_count__lte=door_count_to)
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
