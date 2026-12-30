from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import ServiceLevelReport

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "period_label": "period_label",
    "on_time_percent": "on_time_percent",
    "in_temp_percent": "in_temp_percent",
    "shipment_count": "shipment_count",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "period_label",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = ServiceLevelReport.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in ServiceLevelReport.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    on_time_percent_from = parse_whole(params.get("on_time_percent_from", ""))
    if on_time_percent_from is not None:
        queryset = queryset.filter(on_time_percent__gte=on_time_percent_from)
    on_time_percent_to = parse_whole(params.get("on_time_percent_to", ""))
    if on_time_percent_to is not None:
        queryset = queryset.filter(on_time_percent__lte=on_time_percent_to)
    in_temp_percent_from = parse_whole(params.get("in_temp_percent_from", ""))
    if in_temp_percent_from is not None:
        queryset = queryset.filter(in_temp_percent__gte=in_temp_percent_from)
    in_temp_percent_to = parse_whole(params.get("in_temp_percent_to", ""))
    if in_temp_percent_to is not None:
        queryset = queryset.filter(in_temp_percent__lte=in_temp_percent_to)
    shipment_count_from = parse_whole(params.get("shipment_count_from", ""))
    if shipment_count_from is not None:
        queryset = queryset.filter(shipment_count__gte=shipment_count_from)
    shipment_count_to = parse_whole(params.get("shipment_count_to", ""))
    if shipment_count_to is not None:
        queryset = queryset.filter(shipment_count__lte=shipment_count_to)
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
