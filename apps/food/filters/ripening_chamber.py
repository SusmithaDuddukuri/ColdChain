from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import RipeningChamber

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "ethylene_ppm": "ethylene_ppm",
    "humidity_percent": "humidity_percent",
    "target_temp_c": "target_temp_c",
    "crate_capacity": "crate_capacity",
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
    queryset = RipeningChamber.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in RipeningChamber.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    ethylene_ppm_from = parse_whole(params.get("ethylene_ppm_from", ""))
    if ethylene_ppm_from is not None:
        queryset = queryset.filter(ethylene_ppm__gte=ethylene_ppm_from)
    ethylene_ppm_to = parse_whole(params.get("ethylene_ppm_to", ""))
    if ethylene_ppm_to is not None:
        queryset = queryset.filter(ethylene_ppm__lte=ethylene_ppm_to)
    humidity_percent_from = parse_whole(params.get("humidity_percent_from", ""))
    if humidity_percent_from is not None:
        queryset = queryset.filter(humidity_percent__gte=humidity_percent_from)
    humidity_percent_to = parse_whole(params.get("humidity_percent_to", ""))
    if humidity_percent_to is not None:
        queryset = queryset.filter(humidity_percent__lte=humidity_percent_to)
    target_temp_c_from = parse_number(params.get("target_temp_c_from", ""))
    if target_temp_c_from is not None:
        queryset = queryset.filter(target_temp_c__gte=target_temp_c_from)
    target_temp_c_to = parse_number(params.get("target_temp_c_to", ""))
    if target_temp_c_to is not None:
        queryset = queryset.filter(target_temp_c__lte=target_temp_c_to)
    crate_capacity_from = parse_whole(params.get("crate_capacity_from", ""))
    if crate_capacity_from is not None:
        queryset = queryset.filter(crate_capacity__gte=crate_capacity_from)
    crate_capacity_to = parse_whole(params.get("crate_capacity_to", ""))
    if crate_capacity_to is not None:
        queryset = queryset.filter(crate_capacity__lte=crate_capacity_to)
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
