from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import Proposal

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "value_inr": "value_inr",
    "sent_date": "sent_date",
    "valid_until": "valid_until",
    "accepted": "accepted",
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
    queryset = Proposal.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in Proposal.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    accepted = params.get("accepted", "")
    if accepted in ("yes", "no"):
        queryset = queryset.filter(accepted=accepted == "yes")
    value_inr_from = parse_number(params.get("value_inr_from", ""))
    if value_inr_from is not None:
        queryset = queryset.filter(value_inr__gte=value_inr_from)
    value_inr_to = parse_number(params.get("value_inr_to", ""))
    if value_inr_to is not None:
        queryset = queryset.filter(value_inr__lte=value_inr_to)
    sent_date_from = parse_day(params.get("sent_date_from", ""))
    if sent_date_from is not None:
        queryset = queryset.filter(sent_date__gte=sent_date_from)
    sent_date_to = parse_day(params.get("sent_date_to", ""))
    if sent_date_to is not None:
        queryset = queryset.filter(sent_date__lte=sent_date_to)
    valid_until_from = parse_day(params.get("valid_until_from", ""))
    if valid_until_from is not None:
        queryset = queryset.filter(valid_until__gte=valid_until_from)
    valid_until_to = parse_day(params.get("valid_until_to", ""))
    if valid_until_to is not None:
        queryset = queryset.filter(valid_until__lte=valid_until_to)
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
