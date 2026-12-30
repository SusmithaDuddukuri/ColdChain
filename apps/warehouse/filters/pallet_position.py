from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PalletPosition

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "row_number": "row_number",
    "level_number": "level_number",
    "column_number": "column_number",
    "occupied": "occupied",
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
    queryset = PalletPosition.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PalletPosition.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    occupied = params.get("occupied", "")
    if occupied in ("yes", "no"):
        queryset = queryset.filter(occupied=occupied == "yes")
    row_number_from = parse_whole(params.get("row_number_from", ""))
    if row_number_from is not None:
        queryset = queryset.filter(row_number__gte=row_number_from)
    row_number_to = parse_whole(params.get("row_number_to", ""))
    if row_number_to is not None:
        queryset = queryset.filter(row_number__lte=row_number_to)
    level_number_from = parse_whole(params.get("level_number_from", ""))
    if level_number_from is not None:
        queryset = queryset.filter(level_number__gte=level_number_from)
    level_number_to = parse_whole(params.get("level_number_to", ""))
    if level_number_to is not None:
        queryset = queryset.filter(level_number__lte=level_number_to)
    column_number_from = parse_whole(params.get("column_number_from", ""))
    if column_number_from is not None:
        queryset = queryset.filter(column_number__gte=column_number_from)
    column_number_to = parse_whole(params.get("column_number_to", ""))
    if column_number_to is not None:
        queryset = queryset.filter(column_number__lte=column_number_to)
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
