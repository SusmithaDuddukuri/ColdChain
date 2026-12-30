from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import HumiditySensor

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "serial_number": "serial_number",
    "accuracy_percent": "accuracy_percent",
    "battery_percent": "battery_percent",
    "sample_seconds": "sample_seconds",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "serial_number",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = HumiditySensor.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in HumiditySensor.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    accuracy_percent_from = parse_number(params.get("accuracy_percent_from", ""))
    if accuracy_percent_from is not None:
        queryset = queryset.filter(accuracy_percent__gte=accuracy_percent_from)
    accuracy_percent_to = parse_number(params.get("accuracy_percent_to", ""))
    if accuracy_percent_to is not None:
        queryset = queryset.filter(accuracy_percent__lte=accuracy_percent_to)
    battery_percent_from = parse_whole(params.get("battery_percent_from", ""))
    if battery_percent_from is not None:
        queryset = queryset.filter(battery_percent__gte=battery_percent_from)
    battery_percent_to = parse_whole(params.get("battery_percent_to", ""))
    if battery_percent_to is not None:
        queryset = queryset.filter(battery_percent__lte=battery_percent_to)
    sample_seconds_from = parse_whole(params.get("sample_seconds_from", ""))
    if sample_seconds_from is not None:
        queryset = queryset.filter(sample_seconds__gte=sample_seconds_from)
    sample_seconds_to = parse_whole(params.get("sample_seconds_to", ""))
    if sample_seconds_to is not None:
        queryset = queryset.filter(sample_seconds__lte=sample_seconds_to)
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
