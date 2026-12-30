from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DisposalRecord

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "disposed_qty": "disposed_qty",
    "method_name": "method_name",
    "certificate_ref": "certificate_ref",
    "disposal_date": "disposal_date",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "method_name",
    "certificate_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = DisposalRecord.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DisposalRecord.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    disposed_qty_from = parse_whole(params.get("disposed_qty_from", ""))
    if disposed_qty_from is not None:
        queryset = queryset.filter(disposed_qty__gte=disposed_qty_from)
    disposed_qty_to = parse_whole(params.get("disposed_qty_to", ""))
    if disposed_qty_to is not None:
        queryset = queryset.filter(disposed_qty__lte=disposed_qty_to)
    disposal_date_from = parse_day(params.get("disposal_date_from", ""))
    if disposal_date_from is not None:
        queryset = queryset.filter(disposal_date__gte=disposal_date_from)
    disposal_date_to = parse_day(params.get("disposal_date_to", ""))
    if disposal_date_to is not None:
        queryset = queryset.filter(disposal_date__lte=disposal_date_to)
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
