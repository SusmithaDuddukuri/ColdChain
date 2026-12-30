from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SupplierScorecard

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "delivery_percent": "delivery_percent",
    "quality_percent": "quality_percent",
    "price_percent": "price_percent",
    "period_label": "period_label",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "period_label",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SupplierScorecard.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SupplierScorecard.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    delivery_percent_from = parse_whole(params.get("delivery_percent_from", ""))
    if delivery_percent_from is not None:
        queryset = queryset.filter(delivery_percent__gte=delivery_percent_from)
    delivery_percent_to = parse_whole(params.get("delivery_percent_to", ""))
    if delivery_percent_to is not None:
        queryset = queryset.filter(delivery_percent__lte=delivery_percent_to)
    quality_percent_from = parse_whole(params.get("quality_percent_from", ""))
    if quality_percent_from is not None:
        queryset = queryset.filter(quality_percent__gte=quality_percent_from)
    quality_percent_to = parse_whole(params.get("quality_percent_to", ""))
    if quality_percent_to is not None:
        queryset = queryset.filter(quality_percent__lte=quality_percent_to)
    price_percent_from = parse_whole(params.get("price_percent_from", ""))
    if price_percent_from is not None:
        queryset = queryset.filter(price_percent__gte=price_percent_from)
    price_percent_to = parse_whole(params.get("price_percent_to", ""))
    if price_percent_to is not None:
        queryset = queryset.filter(price_percent__lte=price_percent_to)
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
