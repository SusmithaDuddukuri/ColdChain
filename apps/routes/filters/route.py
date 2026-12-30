from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import Route

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "start_city": "start_city",
    "end_city": "end_city",
    "distance_km": "distance_km",
    "expected_hours": "expected_hours",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "start_city",
    "end_city",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = Route.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in Route.Status.values:
        queryset = queryset.filter(status=status)
    distance_km_from = parse_number(params.get("distance_km_from", ""))
    if distance_km_from is not None:
        queryset = queryset.filter(distance_km__gte=distance_km_from)
    distance_km_to = parse_number(params.get("distance_km_to", ""))
    if distance_km_to is not None:
        queryset = queryset.filter(distance_km__lte=distance_km_to)
    expected_hours_from = parse_number(params.get("expected_hours_from", ""))
    if expected_hours_from is not None:
        queryset = queryset.filter(expected_hours__gte=expected_hours_from)
    expected_hours_to = parse_number(params.get("expected_hours_to", ""))
    if expected_hours_to is not None:
        queryset = queryset.filter(expected_hours__lte=expected_hours_to)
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
