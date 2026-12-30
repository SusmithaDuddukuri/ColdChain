from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import FuelLog

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "litres": "litres",
    "cost_inr": "cost_inr",
    "odometer_km": "odometer_km",
    "station_name": "station_name",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "station_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = FuelLog.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in FuelLog.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    litres_from = parse_number(params.get("litres_from", ""))
    if litres_from is not None:
        queryset = queryset.filter(litres__gte=litres_from)
    litres_to = parse_number(params.get("litres_to", ""))
    if litres_to is not None:
        queryset = queryset.filter(litres__lte=litres_to)
    cost_inr_from = parse_number(params.get("cost_inr_from", ""))
    if cost_inr_from is not None:
        queryset = queryset.filter(cost_inr__gte=cost_inr_from)
    cost_inr_to = parse_number(params.get("cost_inr_to", ""))
    if cost_inr_to is not None:
        queryset = queryset.filter(cost_inr__lte=cost_inr_to)
    odometer_km_from = parse_whole(params.get("odometer_km_from", ""))
    if odometer_km_from is not None:
        queryset = queryset.filter(odometer_km__gte=odometer_km_from)
    odometer_km_to = parse_whole(params.get("odometer_km_to", ""))
    if odometer_km_to is not None:
        queryset = queryset.filter(odometer_km__lte=odometer_km_to)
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
