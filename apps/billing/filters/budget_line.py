from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import BudgetLine

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "cost_centre": "cost_centre",
    "budget_inr": "budget_inr",
    "spent_inr": "spent_inr",
    "fiscal_year": "fiscal_year",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "cost_centre",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = BudgetLine.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in BudgetLine.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    budget_inr_from = parse_number(params.get("budget_inr_from", ""))
    if budget_inr_from is not None:
        queryset = queryset.filter(budget_inr__gte=budget_inr_from)
    budget_inr_to = parse_number(params.get("budget_inr_to", ""))
    if budget_inr_to is not None:
        queryset = queryset.filter(budget_inr__lte=budget_inr_to)
    spent_inr_from = parse_number(params.get("spent_inr_from", ""))
    if spent_inr_from is not None:
        queryset = queryset.filter(spent_inr__gte=spent_inr_from)
    spent_inr_to = parse_number(params.get("spent_inr_to", ""))
    if spent_inr_to is not None:
        queryset = queryset.filter(spent_inr__lte=spent_inr_to)
    fiscal_year_from = parse_whole(params.get("fiscal_year_from", ""))
    if fiscal_year_from is not None:
        queryset = queryset.filter(fiscal_year__gte=fiscal_year_from)
    fiscal_year_to = parse_whole(params.get("fiscal_year_to", ""))
    if fiscal_year_to is not None:
        queryset = queryset.filter(fiscal_year__lte=fiscal_year_to)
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
