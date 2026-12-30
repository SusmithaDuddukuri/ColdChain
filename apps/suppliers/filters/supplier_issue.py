from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import SupplierIssue

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "po_ref": "po_ref",
    "defect_qty": "defect_qty",
    "replacement_sent": "replacement_sent",
    "loss_inr": "loss_inr",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "po_ref",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = SupplierIssue.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in SupplierIssue.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    replacement_sent = params.get("replacement_sent", "")
    if replacement_sent in ("yes", "no"):
        queryset = queryset.filter(replacement_sent=replacement_sent == "yes")
    defect_qty_from = parse_whole(params.get("defect_qty_from", ""))
    if defect_qty_from is not None:
        queryset = queryset.filter(defect_qty__gte=defect_qty_from)
    defect_qty_to = parse_whole(params.get("defect_qty_to", ""))
    if defect_qty_to is not None:
        queryset = queryset.filter(defect_qty__lte=defect_qty_to)
    loss_inr_from = parse_number(params.get("loss_inr_from", ""))
    if loss_inr_from is not None:
        queryset = queryset.filter(loss_inr__gte=loss_inr_from)
    loss_inr_to = parse_number(params.get("loss_inr_to", ""))
    if loss_inr_to is not None:
        queryset = queryset.filter(loss_inr__lte=loss_inr_to)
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
