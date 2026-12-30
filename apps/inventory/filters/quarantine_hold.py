from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import QuarantineHold

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "held_qty": "held_qty",
    "release_date": "release_date",
    "lab_ref": "lab_ref",
    "released": "released",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "lab_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = QuarantineHold.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in QuarantineHold.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    released = params.get("released", "")
    if released in ("yes", "no"):
        queryset = queryset.filter(released=released == "yes")
    held_qty_from = parse_whole(params.get("held_qty_from", ""))
    if held_qty_from is not None:
        queryset = queryset.filter(held_qty__gte=held_qty_from)
    held_qty_to = parse_whole(params.get("held_qty_to", ""))
    if held_qty_to is not None:
        queryset = queryset.filter(held_qty__lte=held_qty_to)
    release_date_from = parse_day(params.get("release_date_from", ""))
    if release_date_from is not None:
        queryset = queryset.filter(release_date__gte=release_date_from)
    release_date_to = parse_day(params.get("release_date_to", ""))
    if release_date_to is not None:
        queryset = queryset.filter(release_date__lte=release_date_to)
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
