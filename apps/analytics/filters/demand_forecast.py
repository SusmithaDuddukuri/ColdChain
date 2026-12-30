from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DemandForecast

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "period_label": "period_label",
    "forecast_qty": "forecast_qty",
    "actual_qty": "actual_qty",
    "confidence_percent": "confidence_percent",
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
    queryset = DemandForecast.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DemandForecast.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    forecast_qty_from = parse_whole(params.get("forecast_qty_from", ""))
    if forecast_qty_from is not None:
        queryset = queryset.filter(forecast_qty__gte=forecast_qty_from)
    forecast_qty_to = parse_whole(params.get("forecast_qty_to", ""))
    if forecast_qty_to is not None:
        queryset = queryset.filter(forecast_qty__lte=forecast_qty_to)
    actual_qty_from = parse_whole(params.get("actual_qty_from", ""))
    if actual_qty_from is not None:
        queryset = queryset.filter(actual_qty__gte=actual_qty_from)
    actual_qty_to = parse_whole(params.get("actual_qty_to", ""))
    if actual_qty_to is not None:
        queryset = queryset.filter(actual_qty__lte=actual_qty_to)
    confidence_percent_from = parse_whole(params.get("confidence_percent_from", ""))
    if confidence_percent_from is not None:
        queryset = queryset.filter(confidence_percent__gte=confidence_percent_from)
    confidence_percent_to = parse_whole(params.get("confidence_percent_to", ""))
    if confidence_percent_to is not None:
        queryset = queryset.filter(confidence_percent__lte=confidence_percent_to)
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
