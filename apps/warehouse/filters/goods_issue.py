from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import GoodsIssue

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "customer_ref": "customer_ref",
    "pallet_count": "pallet_count",
    "loading_temp_c": "loading_temp_c",
    "seal_number": "seal_number",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "customer_ref",
    "seal_number",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = GoodsIssue.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in GoodsIssue.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    pallet_count_from = parse_whole(params.get("pallet_count_from", ""))
    if pallet_count_from is not None:
        queryset = queryset.filter(pallet_count__gte=pallet_count_from)
    pallet_count_to = parse_whole(params.get("pallet_count_to", ""))
    if pallet_count_to is not None:
        queryset = queryset.filter(pallet_count__lte=pallet_count_to)
    loading_temp_c_from = parse_number(params.get("loading_temp_c_from", ""))
    if loading_temp_c_from is not None:
        queryset = queryset.filter(loading_temp_c__gte=loading_temp_c_from)
    loading_temp_c_to = parse_number(params.get("loading_temp_c_to", ""))
    if loading_temp_c_to is not None:
        queryset = queryset.filter(loading_temp_c__lte=loading_temp_c_to)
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
