from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SensorReading

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "temperature_c": "temperature_c",
    "humidity_percent": "humidity_percent",
    "battery_percent": "battery_percent",
    "within_range": "within_range",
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
    queryset = SensorReading.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SensorReading.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    within_range = params.get("within_range", "")
    if within_range in ("yes", "no"):
        queryset = queryset.filter(within_range=within_range == "yes")
    temperature_c_from = parse_number(params.get("temperature_c_from", ""))
    if temperature_c_from is not None:
        queryset = queryset.filter(temperature_c__gte=temperature_c_from)
    temperature_c_to = parse_number(params.get("temperature_c_to", ""))
    if temperature_c_to is not None:
        queryset = queryset.filter(temperature_c__lte=temperature_c_to)
    humidity_percent_from = parse_number(params.get("humidity_percent_from", ""))
    if humidity_percent_from is not None:
        queryset = queryset.filter(humidity_percent__gte=humidity_percent_from)
    humidity_percent_to = parse_number(params.get("humidity_percent_to", ""))
    if humidity_percent_to is not None:
        queryset = queryset.filter(humidity_percent__lte=humidity_percent_to)
    battery_percent_from = parse_whole(params.get("battery_percent_from", ""))
    if battery_percent_from is not None:
        queryset = queryset.filter(battery_percent__gte=battery_percent_from)
    battery_percent_to = parse_whole(params.get("battery_percent_to", ""))
    if battery_percent_to is not None:
        queryset = queryset.filter(battery_percent__lte=battery_percent_to)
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
