from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import FreezerUnit

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "min_temp_c": "min_temp_c",
    "compressor_kw": "compressor_kw",
    "defrost_hours": "defrost_hours",
    "alarm_enabled": "alarm_enabled",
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
    queryset = FreezerUnit.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in FreezerUnit.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    alarm_enabled = params.get("alarm_enabled", "")
    if alarm_enabled in ("yes", "no"):
        queryset = queryset.filter(alarm_enabled=alarm_enabled == "yes")
    min_temp_c_from = parse_number(params.get("min_temp_c_from", ""))
    if min_temp_c_from is not None:
        queryset = queryset.filter(min_temp_c__gte=min_temp_c_from)
    min_temp_c_to = parse_number(params.get("min_temp_c_to", ""))
    if min_temp_c_to is not None:
        queryset = queryset.filter(min_temp_c__lte=min_temp_c_to)
    compressor_kw_from = parse_number(params.get("compressor_kw_from", ""))
    if compressor_kw_from is not None:
        queryset = queryset.filter(compressor_kw__gte=compressor_kw_from)
    compressor_kw_to = parse_number(params.get("compressor_kw_to", ""))
    if compressor_kw_to is not None:
        queryset = queryset.filter(compressor_kw__lte=compressor_kw_to)
    defrost_hours_from = parse_whole(params.get("defrost_hours_from", ""))
    if defrost_hours_from is not None:
        queryset = queryset.filter(defrost_hours__gte=defrost_hours_from)
    defrost_hours_to = parse_whole(params.get("defrost_hours_to", ""))
    if defrost_hours_to is not None:
        queryset = queryset.filter(defrost_hours__lte=defrost_hours_to)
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
