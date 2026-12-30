from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SignatureRequest

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "signer_email": "signer_email",
    "sent_date": "sent_date",
    "signed": "signed",
    "reminder_count": "reminder_count",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "signer_email",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SignatureRequest.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SignatureRequest.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    signed = params.get("signed", "")
    if signed in ("yes", "no"):
        queryset = queryset.filter(signed=signed == "yes")
    sent_date_from = parse_day(params.get("sent_date_from", ""))
    if sent_date_from is not None:
        queryset = queryset.filter(sent_date__gte=sent_date_from)
    sent_date_to = parse_day(params.get("sent_date_to", ""))
    if sent_date_to is not None:
        queryset = queryset.filter(sent_date__lte=sent_date_to)
    reminder_count_from = parse_whole(params.get("reminder_count_from", ""))
    if reminder_count_from is not None:
        queryset = queryset.filter(reminder_count__gte=reminder_count_from)
    reminder_count_to = parse_whole(params.get("reminder_count_to", ""))
    if reminder_count_to is not None:
        queryset = queryset.filter(reminder_count__lte=reminder_count_to)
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
