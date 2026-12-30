from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import KpiDefinition

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "unit_label": "unit_label",
    "target_value": "target_value",
    "warning_value": "warning_value",
    "higher_is_better": "higher_is_better",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "unit_label",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = KpiDefinition.objects.all()
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in KpiDefinition.Status.values:
        queryset = queryset.filter(status=status)
    higher_is_better = params.get("higher_is_better", "")
    if higher_is_better in ("yes", "no"):
        queryset = queryset.filter(higher_is_better=higher_is_better == "yes")
    target_value_from = parse_number(params.get("target_value_from", ""))
    if target_value_from is not None:
        queryset = queryset.filter(target_value__gte=target_value_from)
    target_value_to = parse_number(params.get("target_value_to", ""))
    if target_value_to is not None:
        queryset = queryset.filter(target_value__lte=target_value_to)
    warning_value_from = parse_number(params.get("warning_value_from", ""))
    if warning_value_from is not None:
        queryset = queryset.filter(warning_value__gte=warning_value_from)
    warning_value_to = parse_number(params.get("warning_value_to", ""))
    if warning_value_to is not None:
        queryset = queryset.filter(warning_value__lte=warning_value_to)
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
