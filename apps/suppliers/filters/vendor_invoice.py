from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import VendorInvoice

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "invoice_amount_inr": "invoice_amount_inr",
    "due_date": "due_date",
    "tax_inr": "tax_inr",
    "paid": "paid",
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
    queryset = VendorInvoice.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in VendorInvoice.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    paid = params.get("paid", "")
    if paid in ("yes", "no"):
        queryset = queryset.filter(paid=paid == "yes")
    invoice_amount_inr_from = parse_number(params.get("invoice_amount_inr_from", ""))
    if invoice_amount_inr_from is not None:
        queryset = queryset.filter(invoice_amount_inr__gte=invoice_amount_inr_from)
    invoice_amount_inr_to = parse_number(params.get("invoice_amount_inr_to", ""))
    if invoice_amount_inr_to is not None:
        queryset = queryset.filter(invoice_amount_inr__lte=invoice_amount_inr_to)
    due_date_from = parse_day(params.get("due_date_from", ""))
    if due_date_from is not None:
        queryset = queryset.filter(due_date__gte=due_date_from)
    due_date_to = parse_day(params.get("due_date_to", ""))
    if due_date_to is not None:
        queryset = queryset.filter(due_date__lte=due_date_to)
    tax_inr_from = parse_number(params.get("tax_inr_from", ""))
    if tax_inr_from is not None:
        queryset = queryset.filter(tax_inr__gte=tax_inr_from)
    tax_inr_to = parse_number(params.get("tax_inr_to", ""))
    if tax_inr_to is not None:
        queryset = queryset.filter(tax_inr__lte=tax_inr_to)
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
