from django.db.models import Q

from core.utils import parse_day, parse_number, parse_whole
from ..models import CoolantStock

SORT_FIELDS = {
    "code": "code",
    "name": "name",
    "status": "status",
    "created": "created_at",
    "gel_pack_count": "gel_pack_count",
    "phase_temp_c": "phase_temp_c",
    "pack_weight_g": "pack_weight_g",
    "reusable": "reusable",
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
    queryset = CoolantStock.objects.select_related("parent")
    term = params.get("q", "").strip()
    if term:
        condition = Q()
        for field in SEARCH_FIELDS:
            condition |= Q(**{f"{field}__icontains": term})
        queryset = queryset.filter(condition)
    status = params.get("status", "")
    if status in CoolantStock.Status.values:
        queryset = queryset.filter(status=status)
    parent = params.get("parent", "")
    if parent.isdigit():
        queryset = queryset.filter(parent_id=int(parent))
    reusable = params.get("reusable", "")
    if reusable in ("yes", "no"):
        queryset = queryset.filter(reusable=reusable == "yes")
    gel_pack_count_from = parse_whole(params.get("gel_pack_count_from", ""))
    if gel_pack_count_from is not None:
        queryset = queryset.filter(gel_pack_count__gte=gel_pack_count_from)
    gel_pack_count_to = parse_whole(params.get("gel_pack_count_to", ""))
    if gel_pack_count_to is not None:
        queryset = queryset.filter(gel_pack_count__lte=gel_pack_count_to)
    phase_temp_c_from = parse_number(params.get("phase_temp_c_from", ""))
    if phase_temp_c_from is not None:
        queryset = queryset.filter(phase_temp_c__gte=phase_temp_c_from)
    phase_temp_c_to = parse_number(params.get("phase_temp_c_to", ""))
    if phase_temp_c_to is not None:
        queryset = queryset.filter(phase_temp_c__lte=phase_temp_c_to)
    pack_weight_g_from = parse_whole(params.get("pack_weight_g_from", ""))
    if pack_weight_g_from is not None:
        queryset = queryset.filter(pack_weight_g__gte=pack_weight_g_from)
    pack_weight_g_to = parse_whole(params.get("pack_weight_g_to", ""))
    if pack_weight_g_to is not None:
        queryset = queryset.filter(pack_weight_g__lte=pack_weight_g_to)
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
