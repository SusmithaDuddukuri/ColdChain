from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import IceLinedRefrigerator

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "capacity_litres": "capacity_litres",
    "holdover_hours": "holdover_hours",
    "current_temp_c": "current_temp_c",
    "solar_powered": "solar_powered",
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
    queryset = IceLinedRefrigerator.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in IceLinedRefrigerator.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    solar_powered = params.get("solar_powered", "")
    if solar_powered in ("yes", "no"):
        queryset = queryset.filter(solar_powered=solar_powered == "yes")
    capacity_litres_from = parse_whole(params.get("capacity_litres_from", ""))
    if capacity_litres_from is not None:
        queryset = queryset.filter(capacity_litres__gte=capacity_litres_from)
    capacity_litres_to = parse_whole(params.get("capacity_litres_to", ""))
    if capacity_litres_to is not None:
        queryset = queryset.filter(capacity_litres__lte=capacity_litres_to)
    holdover_hours_from = parse_whole(params.get("holdover_hours_from", ""))
    if holdover_hours_from is not None:
        queryset = queryset.filter(holdover_hours__gte=holdover_hours_from)
    holdover_hours_to = parse_whole(params.get("holdover_hours_to", ""))
    if holdover_hours_to is not None:
        queryset = queryset.filter(holdover_hours__lte=holdover_hours_to)
    current_temp_c_from = parse_number(params.get("current_temp_c_from", ""))
    if current_temp_c_from is not None:
        queryset = queryset.filter(current_temp_c__gte=current_temp_c_from)
    current_temp_c_to = parse_number(params.get("current_temp_c_to", ""))
    if current_temp_c_to is not None:
        queryset = queryset.filter(current_temp_c__lte=current_temp_c_to)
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
