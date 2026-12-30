from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import FuelStation

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "highway_name": "highway_name",
    "diesel_price_inr": "diesel_price_inr",
    "open_all_day": "open_all_day",
    "distance_from_route_km": "distance_from_route_km",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "highway_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = FuelStation.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in FuelStation.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    open_all_day = params.get("open_all_day", "")
    if open_all_day in ("yes", "no"):
        queryset = queryset.filter(open_all_day=open_all_day == "yes")
    diesel_price_inr_from = parse_number(params.get("diesel_price_inr_from", ""))
    if diesel_price_inr_from is not None:
        queryset = queryset.filter(diesel_price_inr__gte=diesel_price_inr_from)
    diesel_price_inr_to = parse_number(params.get("diesel_price_inr_to", ""))
    if diesel_price_inr_to is not None:
        queryset = queryset.filter(diesel_price_inr__lte=diesel_price_inr_to)
    distance_from_route_km_from = parse_number(params.get("distance_from_route_km_from", ""))
    if distance_from_route_km_from is not None:
        queryset = queryset.filter(distance_from_route_km__gte=distance_from_route_km_from)
    distance_from_route_km_to = parse_number(params.get("distance_from_route_km_to", ""))
    if distance_from_route_km_to is not None:
        queryset = queryset.filter(distance_from_route_km__lte=distance_from_route_km_to)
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
