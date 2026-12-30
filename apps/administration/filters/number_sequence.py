from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import NumberSequence

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "prefix_text": "prefix_text",
    "next_number": "next_number",
    "padding_digits": "padding_digits",
    "reset_yearly": "reset_yearly",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "prefix_text",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = NumberSequence.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in NumberSequence.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    reset_yearly = params.get("reset_yearly", "")
    if reset_yearly in ("yes", "no"):
        queryset = queryset.filter(reset_yearly=reset_yearly == "yes")
    next_number_from = parse_whole(params.get("next_number_from", ""))
    if next_number_from is not None:
        queryset = queryset.filter(next_number__gte=next_number_from)
    next_number_to = parse_whole(params.get("next_number_to", ""))
    if next_number_to is not None:
        queryset = queryset.filter(next_number__lte=next_number_to)
    padding_digits_from = parse_whole(params.get("padding_digits_from", ""))
    if padding_digits_from is not None:
        queryset = queryset.filter(padding_digits__gte=padding_digits_from)
    padding_digits_to = parse_whole(params.get("padding_digits_to", ""))
    if padding_digits_to is not None:
        queryset = queryset.filter(padding_digits__lte=padding_digits_to)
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
