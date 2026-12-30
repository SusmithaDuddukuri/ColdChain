from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import VialMonitor

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "vvm_stage": "vvm_stage",
    "vial_count": "vial_count",
    "usable": "usable",
    "checked_by": "checked_by",
    "owner_name": "owner_name",
    "priority_rank": "priority_rank",
    "review_on": "review_on",
    "reference_url": "reference_url",
}

SEARCH_FIELDS = [
    "code",
    "name",
    "checked_by",
    "owner_name",
    "reference_url",
    "notes",
]


def filtered_queryset(params):
    """Apply search, filters and sorting from the query string."""
    queryset = VialMonitor.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in VialMonitor.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    usable = params.get("usable", "")
    if usable in ("yes", "no"):
        queryset = queryset.filter(usable=usable == "yes")
    vvm_stage_from = parse_whole(params.get("vvm_stage_from", ""))
    if vvm_stage_from is not None:
        queryset = queryset.filter(vvm_stage__gte=vvm_stage_from)
    vvm_stage_to = parse_whole(params.get("vvm_stage_to", ""))
    if vvm_stage_to is not None:
        queryset = queryset.filter(vvm_stage__lte=vvm_stage_to)
    vial_count_from = parse_whole(params.get("vial_count_from", ""))
    if vial_count_from is not None:
        queryset = queryset.filter(vial_count__gte=vial_count_from)
    vial_count_to = parse_whole(params.get("vial_count_to", ""))
    if vial_count_to is not None:
        queryset = queryset.filter(vial_count__lte=vial_count_to)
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
