from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ImmunisationCentre

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "district_name": "district_name",
    "ilr_capacity_litres": "ilr_capacity_litres",
    "daily_footfall": "daily_footfall",
    "solar_powered": "solar_powered",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "district_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ImmunisationCentre.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ImmunisationCentre.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    solar_powered = params.get("solar_powered", "")
    if solar_powered in ("yes", "no"):
        queryset = queryset.filter(solar_powered=solar_powered == "yes")
    ilr_capacity_litres_from = parse_whole(params.get("ilr_capacity_litres_from", ""))
    if ilr_capacity_litres_from is not None:
        queryset = queryset.filter(ilr_capacity_litres__gte=ilr_capacity_litres_from)
    ilr_capacity_litres_to = parse_whole(params.get("ilr_capacity_litres_to", ""))
    if ilr_capacity_litres_to is not None:
        queryset = queryset.filter(ilr_capacity_litres__lte=ilr_capacity_litres_to)
    daily_footfall_from = parse_whole(params.get("daily_footfall_from", ""))
    if daily_footfall_from is not None:
        queryset = queryset.filter(daily_footfall__gte=daily_footfall_from)
    daily_footfall_to = parse_whole(params.get("daily_footfall_to", ""))
    if daily_footfall_to is not None:
        queryset = queryset.filter(daily_footfall__lte=daily_footfall_to)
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
