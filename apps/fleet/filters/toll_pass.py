from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import TollPass

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "toll_network": "toll_network",
    "balance_units": "balance_units",
    "expiry_date": "expiry_date",
    "auto_recharge": "auto_recharge",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "toll_network",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = TollPass.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in TollPass.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    auto_recharge = params.get("auto_recharge", "")
    if auto_recharge in ("yes", "no"):
        queryset = queryset.filter(auto_recharge=auto_recharge == "yes")
    balance_units_from = parse_whole(params.get("balance_units_from", ""))
    if balance_units_from is not None:
        queryset = queryset.filter(balance_units__gte=balance_units_from)
    balance_units_to = parse_whole(params.get("balance_units_to", ""))
    if balance_units_to is not None:
        queryset = queryset.filter(balance_units__lte=balance_units_to)
    expiry_date_from = parse_day(params.get("expiry_date_from", ""))
    if expiry_date_from is not None:
        queryset = queryset.filter(expiry_date__gte=expiry_date_from)
    expiry_date_to = parse_day(params.get("expiry_date_to", ""))
    if expiry_date_to is not None:
        queryset = queryset.filter(expiry_date__lte=expiry_date_to)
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
