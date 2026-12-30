from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import BatteryBank

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "capacity_kwh": "capacity_kwh",
    "cycle_count": "cycle_count",
    "health_percent": "health_percent",
    "chemistry_name": "chemistry_name",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "chemistry_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = BatteryBank.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in BatteryBank.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    capacity_kwh_from = parse_number(params.get("capacity_kwh_from", ""))
    if capacity_kwh_from is not None:
        queryset = queryset.filter(capacity_kwh__gte=capacity_kwh_from)
    capacity_kwh_to = parse_number(params.get("capacity_kwh_to", ""))
    if capacity_kwh_to is not None:
        queryset = queryset.filter(capacity_kwh__lte=capacity_kwh_to)
    cycle_count_from = parse_whole(params.get("cycle_count_from", ""))
    if cycle_count_from is not None:
        queryset = queryset.filter(cycle_count__gte=cycle_count_from)
    cycle_count_to = parse_whole(params.get("cycle_count_to", ""))
    if cycle_count_to is not None:
        queryset = queryset.filter(cycle_count__lte=cycle_count_to)
    health_percent_from = parse_whole(params.get("health_percent_from", ""))
    if health_percent_from is not None:
        queryset = queryset.filter(health_percent__gte=health_percent_from)
    health_percent_to = parse_whole(params.get("health_percent_to", ""))
    if health_percent_to is not None:
        queryset = queryset.filter(health_percent__lte=health_percent_to)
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
