from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import TripCheckpoint

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "sequence_no": "sequence_no",
    "latitude": "latitude",
    "longitude": "longitude",
    "arrived_on_time": "arrived_on_time",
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
    queryset = TripCheckpoint.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in TripCheckpoint.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    arrived_on_time = params.get("arrived_on_time", "")
    if arrived_on_time in ("yes", "no"):
        queryset = queryset.filter(arrived_on_time=arrived_on_time == "yes")
    sequence_no_from = parse_whole(params.get("sequence_no_from", ""))
    if sequence_no_from is not None:
        queryset = queryset.filter(sequence_no__gte=sequence_no_from)
    sequence_no_to = parse_whole(params.get("sequence_no_to", ""))
    if sequence_no_to is not None:
        queryset = queryset.filter(sequence_no__lte=sequence_no_to)
    latitude_from = parse_number(params.get("latitude_from", ""))
    if latitude_from is not None:
        queryset = queryset.filter(latitude__gte=latitude_from)
    latitude_to = parse_number(params.get("latitude_to", ""))
    if latitude_to is not None:
        queryset = queryset.filter(latitude__lte=latitude_to)
    longitude_from = parse_number(params.get("longitude_from", ""))
    if longitude_from is not None:
        queryset = queryset.filter(longitude__gte=longitude_from)
    longitude_to = parse_number(params.get("longitude_to", ""))
    if longitude_to is not None:
        queryset = queryset.filter(longitude__lte=longitude_to)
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
