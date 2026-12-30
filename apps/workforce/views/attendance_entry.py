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
from ..filters.attendance_entry import filtered_queryset
from ..forms.attendance_entry import AttendanceEntryForm
from ..models import AttendanceEntry, Employee

PAGE_SIZE = 10


@require_GET
def attendance_entry_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": AttendanceEntry.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "workforce/attendance_entry/list.html", context)


@require_http_methods(["GET", "POST"])
def attendance_entry_create(request):
    if request.method == "POST":
        form = AttendanceEntryForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Attendance Entry {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = AttendanceEntryForm(initial=request.GET.dict())
    return render(request, "workforce/attendance_entry/form.html", {"form": form, "record": None})


@require_GET
def attendance_entry_detail(request, pk):
    record = get_object_or_404(AttendanceEntry, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "workforce/attendance_entry/detail.html", context)


@require_http_methods(["GET", "POST"])
def attendance_entry_update(request, pk):
    record = get_object_or_404(AttendanceEntry, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = AttendanceEntryForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Attendance Entry {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = AttendanceEntryForm(instance=record)
    original = AttendanceEntry.objects.get(pk=pk)
    return render(request, "workforce/attendance_entry/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def attendance_entry_delete(request, pk):
    record = get_object_or_404(AttendanceEntry, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Attendance Entry {code} was deleted.")
        return redirect("workforce:attendance_entry_list")
    return render(request, "workforce/attendance_entry/delete.html", {"record": record})


@require_POST
def attendance_entry_advance(request, pk):
    record = get_object_or_404(AttendanceEntry, pk=pk)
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
def attendance_entry_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="attendance_entry.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Employee ref",
        "Hours worked",
        "Overtime hours",
        "Late arrival",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Employee code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.employee_ref,
            record.hours_worked,
            record.overtime_hours,
            record.late_arrival,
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
def attendance_entry_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def attendance_entry_print(request):
    return render(request, "workforce/attendance_entry/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def attendance_entry_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in AttendanceEntry.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    hours_worked_stats = queryset.aggregate(
        filled=Count("hours_worked"),
        total=Sum("hours_worked"),
        average=Avg("hours_worked"),
        lowest=Min("hours_worked"),
        highest=Max("hours_worked"),
    )
    overtime_hours_stats = queryset.aggregate(
        filled=Count("overtime_hours"),
        total=Sum("overtime_hours"),
        average=Avg("overtime_hours"),
        lowest=Min("overtime_hours"),
        highest=Max("overtime_hours"),
    )
    late_arrival_yes = queryset.filter(late_arrival=True).count()
    late_arrival_percent = round(late_arrival_yes * 100 / total) if total else 0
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
        "hours_worked_stats": hours_worked_stats,
        "overtime_hours_stats": overtime_hours_stats,
        "late_arrival_yes": late_arrival_yes,
        "late_arrival_percent": late_arrival_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "workforce/attendance_entry/report.html", context)



@require_POST
def attendance_entry_clone(request, pk):
    record = get_object_or_404(AttendanceEntry, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while AttendanceEntry.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "RECORDED"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("workforce:attendance_entry_update", record.pk)


@require_POST
def attendance_entry_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = AttendanceEntry.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("workforce:attendance_entry_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("workforce:attendance_entry_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("workforce:attendance_entry_bulk"),
            "list_url": reverse("workforce:attendance_entry_list"),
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
    return redirect("workforce:attendance_entry_list")



@require_http_methods(["GET", "POST"])
def attendance_entry_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(AttendanceEntry, clean_cell(row.get("Status"))),
                "employee_ref": clean_cell(row.get("Employee ref")),
                "hours_worked": clean_cell(row.get("Hours worked")),
                "overtime_hours": clean_cell(row.get("Overtime hours")),
                "late_arrival": clean_cell(row.get("Late arrival")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Employee code"))
            if parent_code:
                parent = Employee.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no employee has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = AttendanceEntryForm(data)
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
            return redirect("workforce:attendance_entry_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import attendance entries",
        "errors": errors[:30],
        "list_url": reverse("workforce:attendance_entry_list"),
        "sample_url": reverse("workforce:attendance_entry_export"),
        "theme": "workforce",
    })



@require_GET
def attendance_entry_history(request, pk):
    record = get_object_or_404(AttendanceEntry, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("workforce:attendance_entry_list"),
        "theme": "workforce",
    })


@require_GET
def attendance_entry_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(AttendanceEntry.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("workforce:attendance_entry_list")
    return render(request, "workforce/attendance_entry/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def attendance_entry_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in AttendanceEntry.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "workforce/attendance_entry/board.html", {"columns": columns})


@require_http_methods(["POST"])
def attendance_entry_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = AttendanceEntryForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def attendance_entry_api_record(request, pk):
    record = AttendanceEntry.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such attendance entry."}, status=404)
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
    form = AttendanceEntryForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def attendance_entry_sheet(request, pk):
    record = get_object_or_404(AttendanceEntry, pk=pk)
    return render(request, "workforce/attendance_entry/sheet.html", {"record": record})
