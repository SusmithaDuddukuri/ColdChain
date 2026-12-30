from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DashboardWidget

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "chart_type": "chart_type",
    "data_source": "data_source",
    "refresh_minutes": "refresh_minutes",
    "column_span": "column_span",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "chart_type",
    "data_source",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DashboardWidget.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DashboardWidget.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    refresh_minutes_from = parse_whole(params.get("refresh_minutes_from", ""))
    if refresh_minutes_from is not None:
        queryset = queryset.filter(refresh_minutes__gte=refresh_minutes_from)
    refresh_minutes_to = parse_whole(params.get("refresh_minutes_to", ""))
    if refresh_minutes_to is not None:
        queryset = queryset.filter(refresh_minutes__lte=refresh_minutes_to)
    column_span_from = parse_whole(params.get("column_span_from", ""))
    if column_span_from is not None:
        queryset = queryset.filter(column_span__gte=column_span_from)
    column_span_to = parse_whole(params.get("column_span_to", ""))
    if column_span_to is not None:
        queryset = queryset.filter(column_span__lte=column_span_to)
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
