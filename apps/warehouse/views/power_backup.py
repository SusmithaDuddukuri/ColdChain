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
from ..filters.power_backup import filtered_queryset
from ..forms.power_backup import PowerBackupForm
from ..models import PowerBackup, Warehouse

PAGE_SIZE = 10


@require_GET
def power_backup_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": PowerBackup.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "warehouse/power_backup/list.html", context)


@require_http_methods(["GET", "POST"])
def power_backup_create(request):
    if request.method == "POST":
        form = PowerBackupForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Power Backup {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = PowerBackupForm(initial=request.GET.dict())
    return render(request, "warehouse/power_backup/form.html", {"form": form, "record": None})


@require_GET
def power_backup_detail(request, pk):
    record = get_object_or_404(PowerBackup, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "warehouse/power_backup/detail.html", context)


@require_http_methods(["GET", "POST"])
def power_backup_update(request, pk):
    record = get_object_or_404(PowerBackup, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = PowerBackupForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Power Backup {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = PowerBackupForm(instance=record)
    original = PowerBackup.objects.get(pk=pk)
    return render(request, "warehouse/power_backup/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def power_backup_delete(request, pk):
    record = get_object_or_404(PowerBackup, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Power Backup {code} was deleted.")
        return redirect("warehouse:power_backup_list")
    return render(request, "warehouse/power_backup/delete.html", {"record": record})


@require_POST
def power_backup_advance(request, pk):
    record = get_object_or_404(PowerBackup, pk=pk)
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
def power_backup_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="power_backup.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Rating kva",
        "Fuel hours",
        "Auto start",
        "Last load (%)",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Warehouse code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.rating_kva,
            record.fuel_hours,
            record.auto_start,
            record.last_load_percent,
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
def power_backup_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def power_backup_print(request):
    return render(request, "warehouse/power_backup/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def power_backup_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in PowerBackup.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    rating_kva_stats = queryset.aggregate(
        filled=Count("rating_kva"),
        total=Sum("rating_kva"),
        average=Avg("rating_kva"),
        lowest=Min("rating_kva"),
        highest=Max("rating_kva"),
    )
    fuel_hours_stats = queryset.aggregate(
        filled=Count("fuel_hours"),
        total=Sum("fuel_hours"),
        average=Avg("fuel_hours"),
        lowest=Min("fuel_hours"),
        highest=Max("fuel_hours"),
    )
    auto_start_yes = queryset.filter(auto_start=True).count()
    auto_start_percent = round(auto_start_yes * 100 / total) if total else 0
    last_load_percent_stats = queryset.aggregate(
        filled=Count("last_load_percent"),
        total=Sum("last_load_percent"),
        average=Avg("last_load_percent"),
        lowest=Min("last_load_percent"),
        highest=Max("last_load_percent"),
    )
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
        "rating_kva_stats": rating_kva_stats,
        "fuel_hours_stats": fuel_hours_stats,
        "auto_start_yes": auto_start_yes,
        "auto_start_percent": auto_start_percent,
        "last_load_percent_stats": last_load_percent_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "warehouse/power_backup/report.html", context)



@require_POST
def power_backup_clone(request, pk):
    record = get_object_or_404(PowerBackup, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while PowerBackup.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("warehouse:power_backup_update", record.pk)


@require_POST
def power_backup_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = PowerBackup.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("warehouse:power_backup_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("warehouse:power_backup_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("warehouse:power_backup_bulk"),
            "list_url": reverse("warehouse:power_backup_list"),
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
    return redirect("warehouse:power_backup_list")



@require_http_methods(["GET", "POST"])
def power_backup_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(PowerBackup, clean_cell(row.get("Status"))),
                "rating_kva": clean_cell(row.get("Rating kva")),
                "fuel_hours": clean_cell(row.get("Fuel hours")),
                "auto_start": clean_cell(row.get("Auto start")),
                "last_load_percent": clean_cell(row.get("Last load (%)")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Warehouse code"))
            if parent_code:
                parent = Warehouse.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no warehouse has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = PowerBackupForm(data)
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
            return redirect("warehouse:power_backup_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import power backups",
        "errors": errors[:30],
        "list_url": reverse("warehouse:power_backup_list"),
        "sample_url": reverse("warehouse:power_backup_export"),
        "theme": "warehouse",
    })



@require_GET
def power_backup_history(request, pk):
    record = get_object_or_404(PowerBackup, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("warehouse:power_backup_list"),
        "theme": "warehouse",
    })


@require_GET
def power_backup_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(PowerBackup.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("warehouse:power_backup_list")
    return render(request, "warehouse/power_backup/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def power_backup_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in PowerBackup.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "warehouse/power_backup/board.html", {"columns": columns})


@require_http_methods(["POST"])
def power_backup_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = PowerBackupForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def power_backup_api_record(request, pk):
    record = PowerBackup.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such power backup."}, status=404)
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
    form = PowerBackupForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def power_backup_sheet(request, pk):
    record = get_object_or_404(PowerBackup, pk=pk)
    return render(request, "warehouse/power_backup/sheet.html", {"record": record})
