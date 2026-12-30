from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import PayrollRun

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "period_label": "period_label",
    "headcount": "headcount",
    "gross_inr": "gross_inr",
    "deductions_inr": "deductions_inr",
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
    queryset = PayrollRun.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in PayrollRun.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    headcount_from = parse_whole(params.get("headcount_from", ""))
    if headcount_from is not None:
        queryset = queryset.filter(headcount__gte=headcount_from)
    headcount_to = parse_whole(params.get("headcount_to", ""))
    if headcount_to is not None:
        queryset = queryset.filter(headcount__lte=headcount_to)
    gross_inr_from = parse_number(params.get("gross_inr_from", ""))
    if gross_inr_from is not None:
        queryset = queryset.filter(gross_inr__gte=gross_inr_from)
    gross_inr_to = parse_number(params.get("gross_inr_to", ""))
    if gross_inr_to is not None:
        queryset = queryset.filter(gross_inr__lte=gross_inr_to)
    deductions_inr_from = parse_number(params.get("deductions_inr_from", ""))
    if deductions_inr_from is not None:
        queryset = queryset.filter(deductions_inr__gte=deductions_inr_from)
    deductions_inr_to = parse_number(params.get("deductions_inr_to", ""))
    if deductions_inr_to is not None:
        queryset = queryset.filter(deductions_inr__lte=deductions_inr_to)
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
