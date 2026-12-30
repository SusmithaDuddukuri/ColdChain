from django.urls import reverse

from .registry import MODULES

NAV_GROUPS = [
    ("Operations", ["fleet", "shipments", "routes", "monitoring", "maintenance"]),
    ("Stock & safety", ["warehouse", "inventory", "pharma", "food", "energy"]),
    ("Business", ["customers", "suppliers", "billing", "documents"]),
    ("People & compliance", ["workforce", "compliance", "security"]),
    ("System", ["analytics", "notifications", "administration"]),
]


def navigation(request):
    """Side menu: a few groups of modules. Record types are listed on each module page."""
    by_slug = {module["slug"]: module for module in MODULES}
    current = request.path.split("/")[1]
    groups = []
    for title, slugs in NAV_GROUPS:
        items = [{**by_slug[slug], "url": reverse(f"{slug}:index"), "active": slug == current} for slug in slugs]
        groups.append({"title": title, "modules": items, "open": current in slugs})
    profile = getattr(request.user, "profile", None) if request.user.is_authenticated else None
    return {"nav_groups": groups, "nav_profile": profile}
