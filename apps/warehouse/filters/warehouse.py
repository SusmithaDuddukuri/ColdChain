from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import Warehouse

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "city": "city",
    "capacity_pallets": "capacity_pallets",
    "area_sqm": "area_sqm",
    "backup_power_hours": "backup_power_hours",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "city",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = Warehouse.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in Warehouse.Status.values:
        queryset = queryset.filter(status=status)
    capacity_pallets_from = parse_whole(params.get("capacity_pallets_from", ""))
    if capacity_pallets_from is not None:
        queryset = queryset.filter(capacity_pallets__gte=capacity_pallets_from)
    capacity_pallets_to = parse_whole(params.get("capacity_pallets_to", ""))
    if capacity_pallets_to is not None:
        queryset = queryset.filter(capacity_pallets__lte=capacity_pallets_to)
    area_sqm_from = parse_number(params.get("area_sqm_from", ""))
    if area_sqm_from is not None:
        queryset = queryset.filter(area_sqm__gte=area_sqm_from)
    area_sqm_to = parse_number(params.get("area_sqm_to", ""))
    if area_sqm_to is not None:
        queryset = queryset.filter(area_sqm__lte=area_sqm_to)
    backup_power_hours_from = parse_whole(params.get("backup_power_hours_from", ""))
    if backup_power_hours_from is not None:
        queryset = queryset.filter(backup_power_hours__gte=backup_power_hours_from)
    backup_power_hours_to = parse_whole(params.get("backup_power_hours_to", ""))
    if backup_power_hours_to is not None:
        queryset = queryset.filter(backup_power_hours__lte=backup_power_hours_to)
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
