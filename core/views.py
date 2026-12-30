from django.apps import apps
from django.contrib.auth.decorators import login_not_required
from django.db import connection
from django.db.models import Q
from django.shortcuts import render
from django.urls import reverse

from .registry import MODULES


def record_counts():
    """Count every record type with a single database query."""
    labels = [item["model"] for module in MODULES for item in module["entities"]]
    parts = [
        f"SELECT %s, COUNT(*) FROM {connection.ops.quote_name(apps.get_model(label)._meta.db_table)}"
        for label in labels
    ]
    with connection.cursor() as cursor:
        cursor.execute(" UNION ALL ".join(parts), labels)
        return dict(cursor.fetchall())


ALERT_MODELS = ("monitoring.ExcursionAlert", "shipments.ShipmentException", "maintenance.BreakdownTicket")


def dashboard(request):
    counts = record_counts()
    modules = []
    for module in MODULES:
        total = sum(counts[item["model"]] for item in module["entities"])
        modules.append({**module, "total": total, "url": reverse(f"{module['slug']}:index")})
    biggest = max((m["total"] for m in modules), default=0) or 1
    for module in modules:
        module["share"] = round(module["total"] * 100 / biggest)
    alerts, alert_total = [], 0
    for label in ALERT_MODELS:
        model = apps.get_model(label)
        matching = model.objects.filter(status="OPEN")
        alert_total += matching.count()
        alerts += [{"record": record, "type": model._meta.verbose_name} for record in matching[:4]]
    return render(request, "dashboard.html", {
        "modules": modules,
        "record_total": sum(m["total"] for m in modules),
        "type_total": len(counts),
        "alerts": alerts,
        "alert_total": alert_total,
    })


@login_not_required
def about(request):
    return render(request, "about.html", {
        "modules": MODULES,
        "type_total": sum(len(module["entities"]) for module in MODULES),
    })


def search(request):
    """Search code and name across every record type."""
    term = request.GET.get("q", "").strip()
    results = []
    if len(term) >= 2:
        for module in MODULES:
            for item in module["entities"]:
                model = apps.get_model(item["model"])
                for record in model.objects.filter(Q(code__icontains=term) | Q(name__icontains=term))[:3]:
                    results.append({"record": record, "type": item["title"], "module": module["title"]})
                if len(results) >= 60:
                    break
            if len(results) >= 60:
                break
    return render(request, "search.html", {"term": term, "results": results[:60]})
