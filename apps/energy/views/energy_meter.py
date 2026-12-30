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
from ..filters.energy_meter import filtered_queryset
from ..forms.energy_meter import EnergyMeterForm
from ..models import EnergyMeter

PAGE_SIZE = 10


@require_GET
def energy_meter_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": EnergyMeter.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "energy/energy_meter/list.html", context)


@require_http_methods(["GET", "POST"])
def energy_meter_create(request):
    if request.method == "POST":
        form = EnergyMeterForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Energy Meter {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = EnergyMeterForm(initial=request.GET.dict())
    return render(request, "energy/energy_meter/form.html", {"form": form, "record": None})


@require_GET
def energy_meter_detail(request, pk):
    record = get_object_or_404(EnergyMeter, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Power Readings",
                "count": record.power_reading_items.count(),
                "list_url": "energy:power_reading_list",
                "create_url": "energy:power_reading_create",
            },
            {
                "title": "Solar Arrays",
                "count": record.solar_array_items.count(),
                "list_url": "energy:solar_array_list",
                "create_url": "energy:solar_array_create",
            },
            {
                "title": "Battery Banks",
                "count": record.battery_bank_items.count(),
                "list_url": "energy:battery_bank_list",
                "create_url": "energy:battery_bank_create",
            },
            {
                "title": "Thermal Storages",
                "count": record.thermal_storage_items.count(),
                "list_url": "energy:thermal_storage_list",
                "create_url": "energy:thermal_storage_create",
            },
            {
                "title": "Carbon Entries",
                "count": record.carbon_entry_items.count(),
                "list_url": "energy:carbon_entry_list",
                "create_url": "energy:carbon_entry_create",
            },
            {
                "title": "Refrigerant Logs",
                "count": record.refrigerant_log_items.count(),
                "list_url": "energy:refrigerant_log_list",
                "create_url": "energy:refrigerant_log_create",
            },
            {
                "title": "Electric Vehicle Charges",
                "count": record.electric_vehicle_charge_items.count(),
                "list_url": "energy:electric_vehicle_charge_list",
                "create_url": "energy:electric_vehicle_charge_create",
            },
            {
                "title": "Water Usages",
                "count": record.water_usage_items.count(),
                "list_url": "energy:water_usage_list",
                "create_url": "energy:water_usage_create",
            },
            {
                "title": "Waste Manifests",
                "count": record.waste_manifest_items.count(),
                "list_url": "energy:waste_manifest_list",
                "create_url": "energy:waste_manifest_create",
            },
            {
                "title": "Sustainability Goals",
                "count": record.sustainability_goal_items.count(),
                "list_url": "energy:sustainability_goal_list",
                "create_url": "energy:sustainability_goal_create",
            },
            {
                "title": "Utility Bills",
                "count": record.utility_bill_items.count(),
                "list_url": "energy:utility_bill_list",
                "create_url": "energy:utility_bill_create",
            },
        ],
    }
    return render(request, "energy/energy_meter/detail.html", context)


@require_http_methods(["GET", "POST"])
def energy_meter_update(request, pk):
    record = get_object_or_404(EnergyMeter, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = EnergyMeterForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Energy Meter {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = EnergyMeterForm(instance=record)
    original = EnergyMeter.objects.get(pk=pk)
    return render(request, "energy/energy_meter/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def energy_meter_delete(request, pk):
    record = get_object_or_404(EnergyMeter, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Energy Meter {code} was deleted.")
        return redirect("energy:energy_meter_list")
    return render(request, "energy/energy_meter/delete.html", {"record": record})


@require_POST
def energy_meter_advance(request, pk):
    record = get_object_or_404(EnergyMeter, pk=pk)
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
def energy_meter_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="energy_meter.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Meter number",
        "Phase count",
        "Max load (kW)",
        "Smart meter",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.meter_number,
            record.phase_count,
            record.max_load_kw,
            record.smart_meter,
            record.owner_name,
            record.priority_rank,
            record.review_on,
            record.reference_url,
            record.notes,
        ]
        # Stop spreadsheet programs from running cell text as a formula.
        writer.writerow([
            "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@")) else value
            for value in row
        ])
    return response


@require_GET
def energy_meter_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def energy_meter_print(request):
    return render(request, "energy/energy_meter/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def energy_meter_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in EnergyMeter.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    phase_count_stats = queryset.aggregate(
        filled=Count("phase_count"),
        total=Sum("phase_count"),
        average=Avg("phase_count"),
        lowest=Min("phase_count"),
        highest=Max("phase_count"),
    )
    max_load_kw_stats = queryset.aggregate(
        filled=Count("max_load_kw"),
        total=Sum("max_load_kw"),
        average=Avg("max_load_kw"),
        lowest=Min("max_load_kw"),
        highest=Max("max_load_kw"),
    )
    smart_meter_yes = queryset.filter(smart_meter=True).count()
    smart_meter_percent = round(smart_meter_yes * 100 / total) if total else 0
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
        "phase_count_stats": phase_count_stats,
        "max_load_kw_stats": max_load_kw_stats,
        "smart_meter_yes": smart_meter_yes,
        "smart_meter_percent": smart_meter_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "energy/energy_meter/report.html", context)



@require_POST
def energy_meter_clone(request, pk):
    record = get_object_or_404(EnergyMeter, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while EnergyMeter.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("energy:energy_meter_update", record.pk)


@require_POST
def energy_meter_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = EnergyMeter.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("energy:energy_meter_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("energy:energy_meter_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("energy:energy_meter_bulk"),
            "list_url": reverse("energy:energy_meter_list"),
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
    return redirect("energy:energy_meter_list")



@require_http_methods(["GET", "POST"])
def energy_meter_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(EnergyMeter, clean_cell(row.get("Status"))),
                "meter_number": clean_cell(row.get("Meter number")),
                "phase_count": clean_cell(row.get("Phase count")),
                "max_load_kw": clean_cell(row.get("Max load (kW)")),
                "smart_meter": clean_cell(row.get("Smart meter")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = EnergyMeterForm(data)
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
            return redirect("energy:energy_meter_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import energy meters",
        "errors": errors[:30],
        "list_url": reverse("energy:energy_meter_list"),
        "sample_url": reverse("energy:energy_meter_export"),
        "theme": "energy",
    })



@require_GET
def energy_meter_history(request, pk):
    record = get_object_or_404(EnergyMeter, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("energy:energy_meter_list"),
        "theme": "energy",
    })


@require_GET
def energy_meter_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(EnergyMeter.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("energy:energy_meter_list")
    return render(request, "energy/energy_meter/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def energy_meter_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in EnergyMeter.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "energy/energy_meter/board.html", {"columns": columns})


@require_http_methods(["POST"])
def energy_meter_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = EnergyMeterForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def energy_meter_api_record(request, pk):
    record = EnergyMeter.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such energy meter."}, status=404)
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
    form = EnergyMeterForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def energy_meter_sheet(request, pk):
    record = get_object_or_404(EnergyMeter, pk=pk)
    return render(request, "energy/energy_meter/sheet.html", {"record": record})
