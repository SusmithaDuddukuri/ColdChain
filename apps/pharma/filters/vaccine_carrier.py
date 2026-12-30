from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import VaccineCarrier

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "capacity_vials": "capacity_vials",
    "ice_pack_count": "ice_pack_count",
    "hold_hours": "hold_hours",
    "cracked": "cracked",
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
    queryset = VaccineCarrier.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in VaccineCarrier.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    cracked = params.get("cracked", "")
    if cracked in ("yes", "no"):
        queryset = queryset.filter(cracked=cracked == "yes")
    capacity_vials_from = parse_whole(params.get("capacity_vials_from", ""))
    if capacity_vials_from is not None:
        queryset = queryset.filter(capacity_vials__gte=capacity_vials_from)
    capacity_vials_to = parse_whole(params.get("capacity_vials_to", ""))
    if capacity_vials_to is not None:
        queryset = queryset.filter(capacity_vials__lte=capacity_vials_to)
    ice_pack_count_from = parse_whole(params.get("ice_pack_count_from", ""))
    if ice_pack_count_from is not None:
        queryset = queryset.filter(ice_pack_count__gte=ice_pack_count_from)
    ice_pack_count_to = parse_whole(params.get("ice_pack_count_to", ""))
    if ice_pack_count_to is not None:
        queryset = queryset.filter(ice_pack_count__lte=ice_pack_count_to)
    hold_hours_from = parse_whole(params.get("hold_hours_from", ""))
    if hold_hours_from is not None:
        queryset = queryset.filter(hold_hours__gte=hold_hours_from)
    hold_hours_to = parse_whole(params.get("hold_hours_to", ""))
    if hold_hours_to is not None:
        queryset = queryset.filter(hold_hours__lte=hold_hours_to)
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
