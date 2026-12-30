from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ThermalStorage

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "storage_kwh": "storage_kwh",
    "medium_name": "medium_name",
    "charge_percent": "charge_percent",
    "phase_temp_c": "phase_temp_c",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "medium_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ThermalStorage.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ThermalStorage.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    storage_kwh_from = parse_number(params.get("storage_kwh_from", ""))
    if storage_kwh_from is not None:
        queryset = queryset.filter(storage_kwh__gte=storage_kwh_from)
    storage_kwh_to = parse_number(params.get("storage_kwh_to", ""))
    if storage_kwh_to is not None:
        queryset = queryset.filter(storage_kwh__lte=storage_kwh_to)
    charge_percent_from = parse_whole(params.get("charge_percent_from", ""))
    if charge_percent_from is not None:
        queryset = queryset.filter(charge_percent__gte=charge_percent_from)
    charge_percent_to = parse_whole(params.get("charge_percent_to", ""))
    if charge_percent_to is not None:
        queryset = queryset.filter(charge_percent__lte=charge_percent_to)
    phase_temp_c_from = parse_number(params.get("phase_temp_c_from", ""))
    if phase_temp_c_from is not None:
        queryset = queryset.filter(phase_temp_c__gte=phase_temp_c_from)
    phase_temp_c_to = parse_number(params.get("phase_temp_c_to", ""))
    if phase_temp_c_to is not None:
        queryset = queryset.filter(phase_temp_c__lte=phase_temp_c_to)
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
