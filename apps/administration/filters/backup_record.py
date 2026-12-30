from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import BackupRecord

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "size_mb": "size_mb",
    "duration_seconds": "duration_seconds",
    "storage_location": "storage_location",
    "verified": "verified",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "storage_location",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = BackupRecord.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in BackupRecord.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    verified = params.get("verified", "")
    if verified in ("yes", "no"):
        queryset = queryset.filter(verified=verified == "yes")
    size_mb_from = parse_whole(params.get("size_mb_from", ""))
    if size_mb_from is not None:
        queryset = queryset.filter(size_mb__gte=size_mb_from)
    size_mb_to = parse_whole(params.get("size_mb_to", ""))
    if size_mb_to is not None:
        queryset = queryset.filter(size_mb__lte=size_mb_to)
    duration_seconds_from = parse_whole(params.get("duration_seconds_from", ""))
    if duration_seconds_from is not None:
        queryset = queryset.filter(duration_seconds__gte=duration_seconds_from)
    duration_seconds_to = parse_whole(params.get("duration_seconds_to", ""))
    if duration_seconds_to is not None:
        queryset = queryset.filter(duration_seconds__lte=duration_seconds_to)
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
