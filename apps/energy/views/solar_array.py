import csv

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg, Count, Max, Min, Sum
from django.db.models import ProtectedError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from core.audit import history_for, log
from core.utils import clean_cell, read_csv, read_json, status_value
from ..filters.solar_array import filtered_queryset
from ..forms.solar_array import SolarArrayForm
from ..models import SolarArray, EnergyMeter

PAGE_SIZE = 10


@require_GET
def solar_array_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": SolarArray.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "energy/solar_array/list.html", context)


@require_http_methods(["GET", "POST"])
def solar_array_create(request):
    if request.method == "POST":
        form = SolarArrayForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Solar Array {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SolarArrayForm(initial=request.GET.dict())
    return render(request, "energy/solar_array/form.html", {"form": form, "record": None})


@require_GET
def solar_array_detail(request, pk):
    record = get_object_or_404(SolarArray, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "energy/solar_array/detail.html", context)


@require_http_methods(["GET", "POST"])
def solar_array_update(request, pk):
    record = get_object_or_404(SolarArray, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = SolarArrayForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Solar Array {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SolarArrayForm(instance=record)
    original = SolarArray.objects.get(pk=pk)
    return render(request, "energy/solar_array/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def solar_array_delete(request, pk):
    record = get_object_or_404(SolarArray, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Solar Array {code} was deleted.")
        return redirect("energy:solar_array_list")
    return render(request, "energy/solar_array/delete.html", {"record": record})


@require_POST
def solar_array_advance(request, pk):
    record = get_object_or_404(SolarArray, pk=pk)
    following = record.next_status()
    if following is None:
        messages.info(request, "This record is already at its final status.")
    else:
        before = record.as_dict()
        record.status = following
        record.save(update_fields=["status", "updated_at"])
        log(request, record, "status changed", before)
        messages.success(request, f"Status changed to {record.get_status_display()}.")
    return redirect(record)


@require_GET
def solar_array_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="solar_array.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Capacity kwp",
        "Panel count",
        "Tilt degrees",
        "Net metered",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Energy Meter code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.capacity_kwp,
            record.panel_count,
            record.tilt_degrees,
            record.net_metered,
            record.owner_name,
            record.priority_rank,
            record.review_on,
            record.reference_url,
            record.notes,
            record.parent.code if record.parent else "",
        ]
        # Stop spreadsheet programs from running cell text as a formula.
        writer.writerow([
            "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@")) else value
            for value in row
        ])
    return response


@require_GET
def solar_array_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def solar_array_print(request):
    return render(request, "energy/solar_array/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def solar_array_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in SolarArray.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    capacity_kwp_stats = queryset.aggregate(
        filled=Count("capacity_kwp"),
        total=Sum("capacity_kwp"),
        average=Avg("capacity_kwp"),
        lowest=Min("capacity_kwp"),
        highest=Max("capacity_kwp"),
    )
    panel_count_stats = queryset.aggregate(
        filled=Count("panel_count"),
        total=Sum("panel_count"),
        average=Avg("panel_count"),
        lowest=Min("panel_count"),
        highest=Max("panel_count"),
    )
    tilt_degrees_stats = queryset.aggregate(
        filled=Count("tilt_degrees"),
        total=Sum("tilt_degrees"),
        average=Avg("tilt_degrees"),
        lowest=Min("tilt_degrees"),
        highest=Max("tilt_degrees"),
    )
    net_metered_yes = queryset.filter(net_metered=True).count()
    net_metered_percent = round(net_metered_yes * 100 / total) if total else 0
    priority_rank_stats = queryset.aggregate(
        filled=Count("priority_rank"),
        total=Sum("priority_rank"),
        average=Avg("priority_rank"),
        lowest=Min("priority_rank"),
        highest=Max("priority_rank"),
    )
    review_on_stats = queryset.aggregate(
        filled=Count("review_on"),
        earliest=Min("review_on"),
        latest=Max("review_on"),
    )
    context = {
        "total": total,
        "by_status": by_status,
        "query": request.GET.urlencode(),
        "capacity_kwp_stats": capacity_kwp_stats,
        "panel_count_stats": panel_count_stats,
        "tilt_degrees_stats": tilt_degrees_stats,
        "net_metered_yes": net_metered_yes,
        "net_metered_percent": net_metered_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "energy/solar_array/report.html", context)



@require_POST
def solar_array_clone(request, pk):
    record = get_object_or_404(SolarArray, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while SolarArray.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("energy:solar_array_update", record.pk)


@require_POST
def solar_array_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = SolarArray.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("energy:solar_array_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("energy:solar_array_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("energy:solar_array_bulk"),
            "list_url": reverse("energy:solar_array_list"),
        })
    done = skipped = 0
    for record in records:
        if action == "advance":
            following = record.next_status()
            if following is None:
                skipped += 1
                continue
            before = record.as_dict()
            record.status = following
            record.save(update_fields=["status", "updated_at"])
            log(request, record, "status changed", before)
        else:
            try:
                with transaction.atomic():
                    log(request, record, "deleted")
                    record.delete()
            except ProtectedError:
                skipped += 1
                continue
        done += 1
    messages.success(request, f"{done} record(s) processed, {skipped} skipped.")
    return redirect("energy:solar_array_list")



@require_http_methods(["GET", "POST"])
def solar_array_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(SolarArray, clean_cell(row.get("Status"))),
                "capacity_kwp": clean_cell(row.get("Capacity kwp")),
                "panel_count": clean_cell(row.get("Panel count")),
                "tilt_degrees": clean_cell(row.get("Tilt degrees")),
                "net_metered": clean_cell(row.get("Net metered")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Energy Meter code"))
            if parent_code:
                parent = EnergyMeter.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no energy meter has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = SolarArrayForm(data)
            if not form.is_valid():
                for field, problems in form.errors.items():
                    errors.append(f"Line {line}, {field}: {problems[0]}")
                continue
            if form.cleaned_data["code"] in seen_codes:
                errors.append(f"Line {line}: the code appears twice in this file.")
                continue
            seen_codes.add(form.cleaned_data["code"])
            forms.append(form)
        if not errors and forms:
            with transaction.atomic():
                for form in forms:
                    log(request, form.save(), 'imported')
            messages.success(request, f"{len(forms)} record(s) imported.")
            return redirect("energy:solar_array_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import solar arrays",
        "errors": errors[:30],
        "list_url": reverse("energy:solar_array_list"),
        "sample_url": reverse("energy:solar_array_export"),
        "theme": "energy",
    })



@require_GET
def solar_array_history(request, pk):
    record = get_object_or_404(SolarArray, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("energy:solar_array_list"),
        "theme": "energy",
    })


@require_GET
def solar_array_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(SolarArray.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("energy:solar_array_list")
    return render(request, "energy/solar_array/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def solar_array_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in SolarArray.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "energy/solar_array/board.html", {"columns": columns})


@require_http_methods(["POST"])
def solar_array_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = SolarArrayForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def solar_array_api_record(request, pk):
    record = SolarArray.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such solar array."}, status=404)
    if request.method == "GET":
        return JsonResponse(record.as_dict())
    if request.method == "DELETE":
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            return JsonResponse({"error": "This record still has linked records."}, status=409)
        return JsonResponse({"deleted": True})
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    before = record.as_dict()
    merged = {key: value for key, value in before.items() if value is not None}
    merged.update(data)
    form = SolarArrayForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def solar_array_sheet(request, pk):
    record = get_object_or_404(SolarArray, pk=pk)
    return render(request, "energy/solar_array/sheet.html", {"record": record})
