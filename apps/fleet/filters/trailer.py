from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import Trailer

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "axle_count": "axle_count",
    "volume_m3": "volume_m3",
    "insulation_grade": "insulation_grade",
    "door_type": "door_type",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "insulation_grade",
    "door_type",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = Trailer.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in Trailer.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    axle_count_from = parse_whole(params.get("axle_count_from", ""))
    if axle_count_from is not None:
        queryset = queryset.filter(axle_count__gte=axle_count_from)
    axle_count_to = parse_whole(params.get("axle_count_to", ""))
    if axle_count_to is not None:
        queryset = queryset.filter(axle_count__lte=axle_count_to)
    volume_m3_from = parse_number(params.get("volume_m3_from", ""))
    if volume_m3_from is not None:
        queryset = queryset.filter(volume_m3__gte=volume_m3_from)
    volume_m3_to = parse_number(params.get("volume_m3_to", ""))
    if volume_m3_to is not None:
        queryset = queryset.filter(volume_m3__lte=volume_m3_to)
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
