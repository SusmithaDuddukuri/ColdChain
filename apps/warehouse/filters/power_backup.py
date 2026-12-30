from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PowerBackup

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "rating_kva": "rating_kva",
    "fuel_hours": "fuel_hours",
    "auto_start": "auto_start",
    "last_load_percent": "last_load_percent",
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
    queryset = PowerBackup.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PowerBackup.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    auto_start = params.get("auto_start", "")
    if auto_start in ("yes", "no"):
        queryset = queryset.filter(auto_start=auto_start == "yes")
    rating_kva_from = parse_number(params.get("rating_kva_from", ""))
    if rating_kva_from is not None:
        queryset = queryset.filter(rating_kva__gte=rating_kva_from)
    rating_kva_to = parse_number(params.get("rating_kva_to", ""))
    if rating_kva_to is not None:
        queryset = queryset.filter(rating_kva__lte=rating_kva_to)
    fuel_hours_from = parse_whole(params.get("fuel_hours_from", ""))
    if fuel_hours_from is not None:
        queryset = queryset.filter(fuel_hours__gte=fuel_hours_from)
    fuel_hours_to = parse_whole(params.get("fuel_hours_to", ""))
    if fuel_hours_to is not None:
        queryset = queryset.filter(fuel_hours__lte=fuel_hours_to)
    last_load_percent_from = parse_whole(params.get("last_load_percent_from", ""))
    if last_load_percent_from is not None:
        queryset = queryset.filter(last_load_percent__gte=last_load_percent_from)
    last_load_percent_to = parse_whole(params.get("last_load_percent_to", ""))
    if last_load_percent_to is not None:
        queryset = queryset.filter(last_load_percent__lte=last_load_percent_to)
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
