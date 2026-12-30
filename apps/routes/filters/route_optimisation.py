from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import RouteOptimisation

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "saved_km": "saved_km",
    "saved_minutes": "saved_minutes",
    "algorithm_name": "algorithm_name",
    "applied": "applied",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "algorithm_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = RouteOptimisation.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in RouteOptimisation.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    applied = params.get("applied", "")
    if applied in ("yes", "no"):
        queryset = queryset.filter(applied=applied == "yes")
    saved_km_from = parse_number(params.get("saved_km_from", ""))
    if saved_km_from is not None:
        queryset = queryset.filter(saved_km__gte=saved_km_from)
    saved_km_to = parse_number(params.get("saved_km_to", ""))
    if saved_km_to is not None:
        queryset = queryset.filter(saved_km__lte=saved_km_to)
    saved_minutes_from = parse_whole(params.get("saved_minutes_from", ""))
    if saved_minutes_from is not None:
        queryset = queryset.filter(saved_minutes__gte=saved_minutes_from)
    saved_minutes_to = parse_whole(params.get("saved_minutes_to", ""))
    if saved_minutes_to is not None:
        queryset = queryset.filter(saved_minutes__lte=saved_minutes_to)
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
