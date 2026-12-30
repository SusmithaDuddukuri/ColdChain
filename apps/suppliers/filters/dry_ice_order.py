from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import DryIceOrder

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "quantity_kg": "quantity_kg",
    "pellet_size_mm": "pellet_size_mm",
    "delivery_date": "delivery_date",
    "price_inr": "price_inr",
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
    queryset = DryIceOrder.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in DryIceOrder.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    quantity_kg_from = parse_number(params.get("quantity_kg_from", ""))
    if quantity_kg_from is not None:
        queryset = queryset.filter(quantity_kg__gte=quantity_kg_from)
    quantity_kg_to = parse_number(params.get("quantity_kg_to", ""))
    if quantity_kg_to is not None:
        queryset = queryset.filter(quantity_kg__lte=quantity_kg_to)
    pellet_size_mm_from = parse_number(params.get("pellet_size_mm_from", ""))
    if pellet_size_mm_from is not None:
        queryset = queryset.filter(pellet_size_mm__gte=pellet_size_mm_from)
    pellet_size_mm_to = parse_number(params.get("pellet_size_mm_to", ""))
    if pellet_size_mm_to is not None:
        queryset = queryset.filter(pellet_size_mm__lte=pellet_size_mm_to)
    delivery_date_from = parse_day(params.get("delivery_date_from", ""))
    if delivery_date_from is not None:
        queryset = queryset.filter(delivery_date__gte=delivery_date_from)
    delivery_date_to = parse_day(params.get("delivery_date_to", ""))
    if delivery_date_to is not None:
        queryset = queryset.filter(delivery_date__lte=delivery_date_to)
    price_inr_from = parse_number(params.get("price_inr_from", ""))
    if price_inr_from is not None:
        queryset = queryset.filter(price_inr__gte=price_inr_from)
    price_inr_to = parse_number(params.get("price_inr_to", ""))
    if price_inr_to is not None:
        queryset = queryset.filter(price_inr__lte=price_inr_to)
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
