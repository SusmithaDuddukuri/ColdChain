from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DataImport

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "source_file": "source_file",
    "row_count": "row_count",
    "error_count": "error_count",
    "completed": "completed",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "source_file",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DataImport.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DataImport.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    completed = params.get("completed", "")
    if completed in ("yes", "no"):
        queryset = queryset.filter(completed=completed == "yes")
    row_count_from = parse_whole(params.get("row_count_from", ""))
    if row_count_from is not None:
        queryset = queryset.filter(row_count__gte=row_count_from)
    row_count_to = parse_whole(params.get("row_count_to", ""))
    if row_count_to is not None:
        queryset = queryset.filter(row_count__lte=row_count_to)
    error_count_from = parse_whole(params.get("error_count_from", ""))
    if error_count_from is not None:
        queryset = queryset.filter(error_count__gte=error_count_from)
    error_count_to = parse_whole(params.get("error_count_to", ""))
    if error_count_to is not None:
        queryset = queryset.filter(error_count__lte=error_count_to)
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
