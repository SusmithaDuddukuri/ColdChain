from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DataLogger

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "memory_records": "memory_records",
    "usb_download": "usb_download",
    "firmware_version": "firmware_version",
    "start_delay_minutes": "start_delay_minutes",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "firmware_version",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DataLogger.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DataLogger.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    usb_download = params.get("usb_download", "")
    if usb_download in ("yes", "no"):
        queryset = queryset.filter(usb_download=usb_download == "yes")
    memory_records_from = parse_whole(params.get("memory_records_from", ""))
    if memory_records_from is not None:
        queryset = queryset.filter(memory_records__gte=memory_records_from)
    memory_records_to = parse_whole(params.get("memory_records_to", ""))
    if memory_records_to is not None:
        queryset = queryset.filter(memory_records__lte=memory_records_to)
    start_delay_minutes_from = parse_whole(params.get("start_delay_minutes_from", ""))
    if start_delay_minutes_from is not None:
        queryset = queryset.filter(start_delay_minutes__gte=start_delay_minutes_from)
    start_delay_minutes_to = parse_whole(params.get("start_delay_minutes_to", ""))
    if start_delay_minutes_to is not None:
        queryset = queryset.filter(start_delay_minutes__lte=start_delay_minutes_to)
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
