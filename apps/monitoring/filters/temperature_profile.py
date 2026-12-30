from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import TemperatureProfile

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "min_temp_c": "min_temp_c",
    "max_temp_c": "max_temp_c",
    "max_excursion_minutes": "max_excursion_minutes",
    "freeze_sensitive": "freeze_sensitive",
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
    queryset = TemperatureProfile.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in TemperatureProfile.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    freeze_sensitive = params.get("freeze_sensitive", "")
    if freeze_sensitive in ("yes", "no"):
        queryset = queryset.filter(freeze_sensitive=freeze_sensitive == "yes")
    min_temp_c_from = parse_number(params.get("min_temp_c_from", ""))
    if min_temp_c_from is not None:
        queryset = queryset.filter(min_temp_c__gte=min_temp_c_from)
    min_temp_c_to = parse_number(params.get("min_temp_c_to", ""))
    if min_temp_c_to is not None:
        queryset = queryset.filter(min_temp_c__lte=min_temp_c_to)
    max_temp_c_from = parse_number(params.get("max_temp_c_from", ""))
    if max_temp_c_from is not None:
        queryset = queryset.filter(max_temp_c__gte=max_temp_c_from)
    max_temp_c_to = parse_number(params.get("max_temp_c_to", ""))
    if max_temp_c_to is not None:
        queryset = queryset.filter(max_temp_c__lte=max_temp_c_to)
    max_excursion_minutes_from = parse_whole(params.get("max_excursion_minutes_from", ""))
    if max_excursion_minutes_from is not None:
        queryset = queryset.filter(max_excursion_minutes__gte=max_excursion_minutes_from)
    max_excursion_minutes_to = parse_whole(params.get("max_excursion_minutes_to", ""))
    if max_excursion_minutes_to is not None:
        queryset = queryset.filter(max_excursion_minutes__lte=max_excursion_minutes_to)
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
