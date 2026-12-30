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
from ..filters.part_requisition import filtered_queryset
from ..forms.part_requisition import PartRequisitionForm
from ..models import PartRequisition, ServiceWorkshop

PAGE_SIZE = 10


@require_GET
def part_requisition_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": PartRequisition.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "maintenance/part_requisition/list.html", context)


@require_http_methods(["GET", "POST"])
def part_requisition_create(request):
    if request.method == "POST":
        form = PartRequisitionForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Part Requisition {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = PartRequisitionForm(initial=request.GET.dict())
    return render(request, "maintenance/part_requisition/form.html", {"form": form, "record": None})


@require_GET
def part_requisition_detail(request, pk):
    record = get_object_or_404(PartRequisition, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "maintenance/part_requisition/detail.html", context)


@require_http_methods(["GET", "POST"])
def part_requisition_update(request, pk):
    record = get_object_or_404(PartRequisition, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = PartRequisitionForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Part Requisition {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = PartRequisitionForm(instance=record)
    original = PartRequisition.objects.get(pk=pk)
    return render(request, "maintenance/part_requisition/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def part_requisition_delete(request, pk):
    record = get_object_or_404(PartRequisition, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Part Requisition {code} was deleted.")
        return redirect("maintenance:part_requisition_list")
    return render(request, "maintenance/part_requisition/delete.html", {"record": record})


@require_POST
def part_requisition_advance(request, pk):
    record = get_object_or_404(PartRequisition, pk=pk)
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
def part_requisition_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="part_requisition.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Part number",
        "Quantity",
        "Requested by",
        "Approved",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Service Workshop code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.part_number,
            record.quantity,
            record.requested_by,
            record.approved,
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
def part_requisition_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def part_requisition_print(request):
    return render(request, "maintenance/part_requisition/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def part_requisition_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in PartRequisition.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    quantity_stats = queryset.aggregate(
        filled=Count("quantity"),
        total=Sum("quantity"),
        average=Avg("quantity"),
        lowest=Min("quantity"),
        highest=Max("quantity"),
    )
    approved_yes = queryset.filter(approved=True).count()
    approved_percent = round(approved_yes * 100 / total) if total else 0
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
        "quantity_stats": quantity_stats,
        "approved_yes": approved_yes,
        "approved_percent": approved_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "maintenance/part_requisition/report.html", context)



@require_POST
def part_requisition_clone(request, pk):
    record = get_object_or_404(PartRequisition, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while PartRequisition.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("maintenance:part_requisition_update", record.pk)


@require_POST
def part_requisition_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = PartRequisition.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("maintenance:part_requisition_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("maintenance:part_requisition_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("maintenance:part_requisition_bulk"),
            "list_url": reverse("maintenance:part_requisition_list"),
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
    return redirect("maintenance:part_requisition_list")



@require_http_methods(["GET", "POST"])
def part_requisition_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(PartRequisition, clean_cell(row.get("Status"))),
                "part_number": clean_cell(row.get("Part number")),
                "quantity": clean_cell(row.get("Quantity")),
                "requested_by": clean_cell(row.get("Requested by")),
                "approved": clean_cell(row.get("Approved")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Service Workshop code"))
            if parent_code:
                parent = ServiceWorkshop.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no service workshop has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = PartRequisitionForm(data)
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
            return redirect("maintenance:part_requisition_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import part requisitions",
        "errors": errors[:30],
        "list_url": reverse("maintenance:part_requisition_list"),
        "sample_url": reverse("maintenance:part_requisition_export"),
        "theme": "maintenance",
    })



@require_GET
def part_requisition_history(request, pk):
    record = get_object_or_404(PartRequisition, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("maintenance:part_requisition_list"),
        "theme": "maintenance",
    })


@require_GET
def part_requisition_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(PartRequisition.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("maintenance:part_requisition_list")
    return render(request, "maintenance/part_requisition/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def part_requisition_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in PartRequisition.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "maintenance/part_requisition/board.html", {"columns": columns})


@require_http_methods(["POST"])
def part_requisition_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = PartRequisitionForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def part_requisition_api_record(request, pk):
    record = PartRequisition.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such part requisition."}, status=404)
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
    form = PartRequisitionForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def part_requisition_sheet(request, pk):
    record = get_object_or_404(PartRequisition, pk=pk)
    return render(request, "maintenance/part_requisition/sheet.html", {"record": record})
