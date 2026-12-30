from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import GoodsReceipt

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "supplier_ref": "supplier_ref",
    "pallet_count": "pallet_count",
    "received_temp_c": "received_temp_c",
    "damaged_count": "damaged_count",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "supplier_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = GoodsReceipt.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in GoodsReceipt.Status.values:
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
    received_temp_c_from = parse_number(params.get("received_temp_c_from", ""))
    if received_temp_c_from is not None:
        queryset = queryset.filter(received_temp_c__gte=received_temp_c_from)
    received_temp_c_to = parse_number(params.get("received_temp_c_to", ""))
    if received_temp_c_to is not None:
        queryset = queryset.filter(received_temp_c__lte=received_temp_c_to)
    damaged_count_from = parse_whole(params.get("damaged_count_from", ""))
    if damaged_count_from is not None:
        queryset = queryset.filter(damaged_count__gte=damaged_count_from)
    damaged_count_to = parse_whole(params.get("damaged_count_to", ""))
    if damaged_count_to is not None:
        queryset = queryset.filter(damaged_count__lte=damaged_count_to)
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
