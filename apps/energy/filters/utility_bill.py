from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import UtilityBill

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "provider_name": "provider_name",
    "units_kwh": "units_kwh",
    "amount_inr": "amount_inr",
    "due_date": "due_date",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "provider_name",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = UtilityBill.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in UtilityBill.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    units_kwh_from = parse_number(params.get("units_kwh_from", ""))
    if units_kwh_from is not None:
        queryset = queryset.filter(units_kwh__gte=units_kwh_from)
    units_kwh_to = parse_number(params.get("units_kwh_to", ""))
    if units_kwh_to is not None:
        queryset = queryset.filter(units_kwh__lte=units_kwh_to)
    amount_inr_from = parse_number(params.get("amount_inr_from", ""))
    if amount_inr_from is not None:
        queryset = queryset.filter(amount_inr__gte=amount_inr_from)
    amount_inr_to = parse_number(params.get("amount_inr_to", ""))
    if amount_inr_to is not None:
        queryset = queryset.filter(amount_inr__lte=amount_inr_to)
    due_date_from = parse_day(params.get("due_date_from", ""))
    if due_date_from is not None:
        queryset = queryset.filter(due_date__gte=due_date_from)
    due_date_to = parse_day(params.get("due_date_to", ""))
    if due_date_to is not None:
        queryset = queryset.filter(due_date__lte=due_date_to)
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
