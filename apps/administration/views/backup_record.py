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
from ..filters.backup_record import filtered_queryset
from ..forms.backup_record import BackupRecordForm
from ..models import BackupRecord, Branch

PAGE_SIZE = 10


@require_GET
def backup_record_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": BackupRecord.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "administration/backup_record/list.html", context)


@require_http_methods(["GET", "POST"])
def backup_record_create(request):
    if request.method == "POST":
        form = BackupRecordForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Backup Record {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = BackupRecordForm(initial=request.GET.dict())
    return render(request, "administration/backup_record/form.html", {"form": form, "record": None})


@require_GET
def backup_record_detail(request, pk):
    record = get_object_or_404(BackupRecord, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "administration/backup_record/detail.html", context)


@require_http_methods(["GET", "POST"])
def backup_record_update(request, pk):
    record = get_object_or_404(BackupRecord, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = BackupRecordForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Backup Record {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = BackupRecordForm(instance=record)
    original = BackupRecord.objects.get(pk=pk)
    return render(request, "administration/backup_record/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def backup_record_delete(request, pk):
    record = get_object_or_404(BackupRecord, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Backup Record {code} was deleted.")
        return redirect("administration:backup_record_list")
    return render(request, "administration/backup_record/delete.html", {"record": record})


@require_POST
def backup_record_advance(request, pk):
    record = get_object_or_404(BackupRecord, pk=pk)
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
def backup_record_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="backup_record.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Size mb",
        "Duration seconds",
        "Storage location",
        "Verified",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Branch code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.size_mb,
            record.duration_seconds,
            record.storage_location,
            record.verified,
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
def backup_record_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def backup_record_print(request):
    return render(request, "administration/backup_record/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def backup_record_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in BackupRecord.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    size_mb_stats = queryset.aggregate(
        filled=Count("size_mb"),
        total=Sum("size_mb"),
        average=Avg("size_mb"),
        lowest=Min("size_mb"),
        highest=Max("size_mb"),
    )
    duration_seconds_stats = queryset.aggregate(
        filled=Count("duration_seconds"),
        total=Sum("duration_seconds"),
        average=Avg("duration_seconds"),
        lowest=Min("duration_seconds"),
        highest=Max("duration_seconds"),
    )
    verified_yes = queryset.filter(verified=True).count()
    verified_percent = round(verified_yes * 100 / total) if total else 0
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
        "size_mb_stats": size_mb_stats,
        "duration_seconds_stats": duration_seconds_stats,
        "verified_yes": verified_yes,
        "verified_percent": verified_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "administration/backup_record/report.html", context)



@require_POST
def backup_record_clone(request, pk):
    record = get_object_or_404(BackupRecord, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while BackupRecord.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "RECORDED"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("administration:backup_record_update", record.pk)


@require_POST
def backup_record_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = BackupRecord.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("administration:backup_record_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("administration:backup_record_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("administration:backup_record_bulk"),
            "list_url": reverse("administration:backup_record_list"),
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
    return redirect("administration:backup_record_list")



@require_http_methods(["GET", "POST"])
def backup_record_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(BackupRecord, clean_cell(row.get("Status"))),
                "size_mb": clean_cell(row.get("Size mb")),
                "duration_seconds": clean_cell(row.get("Duration seconds")),
                "storage_location": clean_cell(row.get("Storage location")),
                "verified": clean_cell(row.get("Verified")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Branch code"))
            if parent_code:
                parent = Branch.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no branch has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = BackupRecordForm(data)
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
            return redirect("administration:backup_record_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import backup records",
        "errors": errors[:30],
        "list_url": reverse("administration:backup_record_list"),
        "sample_url": reverse("administration:backup_record_export"),
        "theme": "administration",
    })



@require_GET
def backup_record_history(request, pk):
    record = get_object_or_404(BackupRecord, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("administration:backup_record_list"),
        "theme": "administration",
    })


@require_GET
def backup_record_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(BackupRecord.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("administration:backup_record_list")
    return render(request, "administration/backup_record/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def backup_record_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in BackupRecord.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "administration/backup_record/board.html", {"columns": columns})


@require_http_methods(["POST"])
def backup_record_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = BackupRecordForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def backup_record_api_record(request, pk):
    record = BackupRecord.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such backup record."}, status=404)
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
    form = BackupRecordForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def backup_record_sheet(request, pk):
    record = get_object_or_404(BackupRecord, pk=pk)
    return render(request, "administration/backup_record/sheet.html", {"record": record})
