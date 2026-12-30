from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import Geofence

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "latitude": "latitude",
    "longitude": "longitude",
    "radius_m": "radius_m",
    "entry_alert": "entry_alert",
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
    queryset = Geofence.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in Geofence.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    entry_alert = params.get("entry_alert", "")
    if entry_alert in ("yes", "no"):
        queryset = queryset.filter(entry_alert=entry_alert == "yes")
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
    radius_m_from = parse_whole(params.get("radius_m_from", ""))
    if radius_m_from is not None:
        queryset = queryset.filter(radius_m__gte=radius_m_from)
    radius_m_to = parse_whole(params.get("radius_m_to", ""))
    if radius_m_to is not None:
        queryset = queryset.filter(radius_m__lte=radius_m_to)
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
