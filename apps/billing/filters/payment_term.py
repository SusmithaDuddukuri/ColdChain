from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PaymentTerm

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "due_days": "due_days",
    "discount_percent": "discount_percent",
    "grace_days": "grace_days",
    "late_fee_inr": "late_fee_inr",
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
    queryset = PaymentTerm.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PaymentTerm.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    due_days_from = parse_whole(params.get("due_days_from", ""))
    if due_days_from is not None:
        queryset = queryset.filter(due_days__gte=due_days_from)
    due_days_to = parse_whole(params.get("due_days_to", ""))
    if due_days_to is not None:
        queryset = queryset.filter(due_days__lte=due_days_to)
    discount_percent_from = parse_number(params.get("discount_percent_from", ""))
    if discount_percent_from is not None:
        queryset = queryset.filter(discount_percent__gte=discount_percent_from)
    discount_percent_to = parse_number(params.get("discount_percent_to", ""))
    if discount_percent_to is not None:
        queryset = queryset.filter(discount_percent__lte=discount_percent_to)
    grace_days_from = parse_whole(params.get("grace_days_from", ""))
    if grace_days_from is not None:
        queryset = queryset.filter(grace_days__gte=grace_days_from)
    grace_days_to = parse_whole(params.get("grace_days_to", ""))
    if grace_days_to is not None:
        queryset = queryset.filter(grace_days__lte=grace_days_to)
    late_fee_inr_from = parse_number(params.get("late_fee_inr_from", ""))
    if late_fee_inr_from is not None:
        queryset = queryset.filter(late_fee_inr__gte=late_fee_inr_from)
    late_fee_inr_to = parse_number(params.get("late_fee_inr_to", ""))
    if late_fee_inr_to is not None:
        queryset = queryset.filter(late_fee_inr__lte=late_fee_inr_to)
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
