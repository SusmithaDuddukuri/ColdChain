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
from ..filters.supplier_issue import filtered_queryset
from ..forms.supplier_issue import SupplierIssueForm
from ..models import SupplierIssue, Supplier

PAGE_SIZE = 10


@require_GET
def supplier_issue_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": SupplierIssue.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "suppliers/supplier_issue/list.html", context)


@require_http_methods(["GET", "POST"])
def supplier_issue_create(request):
    if request.method == "POST":
        form = SupplierIssueForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Supplier Issue {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SupplierIssueForm(initial=request.GET.dict())
    return render(request, "suppliers/supplier_issue/form.html", {"form": form, "record": None})


@require_GET
def supplier_issue_detail(request, pk):
    record = get_object_or_404(SupplierIssue, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "suppliers/supplier_issue/detail.html", context)


@require_http_methods(["GET", "POST"])
def supplier_issue_update(request, pk):
    record = get_object_or_404(SupplierIssue, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = SupplierIssueForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Supplier Issue {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SupplierIssueForm(instance=record)
    original = SupplierIssue.objects.get(pk=pk)
    return render(request, "suppliers/supplier_issue/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def supplier_issue_delete(request, pk):
    record = get_object_or_404(SupplierIssue, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Supplier Issue {code} was deleted.")
        return redirect("suppliers:supplier_issue_list")
    return render(request, "suppliers/supplier_issue/delete.html", {"record": record})


@require_POST
def supplier_issue_advance(request, pk):
    record = get_object_or_404(SupplierIssue, pk=pk)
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
def supplier_issue_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="supplier_issue.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Po ref",
        "Defect qty",
        "Replacement sent",
        "Loss (₹)",
        "Owner name",
        "Priority rank",
        "Review on",
        "Reference url",
        "Notes",
        "Supplier code",
    ])
    for record in filtered_queryset(request.GET):
        row = [
            record.code,
            record.name,
            record.get_status_display(),
            record.po_ref,
            record.defect_qty,
            record.replacement_sent,
            record.loss_inr,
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
def supplier_issue_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def supplier_issue_print(request):
    return render(request, "suppliers/supplier_issue/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def supplier_issue_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in SupplierIssue.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    defect_qty_stats = queryset.aggregate(
        filled=Count("defect_qty"),
        total=Sum("defect_qty"),
        average=Avg("defect_qty"),
        lowest=Min("defect_qty"),
        highest=Max("defect_qty"),
    )
    replacement_sent_yes = queryset.filter(replacement_sent=True).count()
    replacement_sent_percent = round(replacement_sent_yes * 100 / total) if total else 0
    loss_inr_stats = queryset.aggregate(
        filled=Count("loss_inr"),
        total=Sum("loss_inr"),
        average=Avg("loss_inr"),
        lowest=Min("loss_inr"),
        highest=Max("loss_inr"),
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
        "defect_qty_stats": defect_qty_stats,
        "replacement_sent_yes": replacement_sent_yes,
        "replacement_sent_percent": replacement_sent_percent,
        "loss_inr_stats": loss_inr_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "suppliers/supplier_issue/report.html", context)



@require_POST
def supplier_issue_clone(request, pk):
    record = get_object_or_404(SupplierIssue, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while SupplierIssue.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "OPEN"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("suppliers:supplier_issue_update", record.pk)


@require_POST
def supplier_issue_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = SupplierIssue.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("suppliers:supplier_issue_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("suppliers:supplier_issue_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("suppliers:supplier_issue_bulk"),
            "list_url": reverse("suppliers:supplier_issue_list"),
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
    return redirect("suppliers:supplier_issue_list")



@require_http_methods(["GET", "POST"])
def supplier_issue_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(SupplierIssue, clean_cell(row.get("Status"))),
                "po_ref": clean_cell(row.get("Po ref")),
                "defect_qty": clean_cell(row.get("Defect qty")),
                "replacement_sent": clean_cell(row.get("Replacement sent")),
                "loss_inr": clean_cell(row.get("Loss (₹)")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            parent_code = clean_cell(row.get("Supplier code"))
            if parent_code:
                parent = Supplier.objects.filter(code=parent_code.upper()).first()
                if parent is None:
                    errors.append(f"Line {line}: no supplier has the code {parent_code}.")
                    continue
                data["parent"] = parent.pk
            form = SupplierIssueForm(data)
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
            return redirect("suppliers:supplier_issue_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import supplier issues",
        "errors": errors[:30],
        "list_url": reverse("suppliers:supplier_issue_list"),
        "sample_url": reverse("suppliers:supplier_issue_export"),
        "theme": "suppliers",
    })



@require_GET
def supplier_issue_history(request, pk):
    record = get_object_or_404(SupplierIssue, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("suppliers:supplier_issue_list"),
        "theme": "suppliers",
    })


@require_GET
def supplier_issue_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(SupplierIssue.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("suppliers:supplier_issue_list")
    return render(request, "suppliers/supplier_issue/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def supplier_issue_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in SupplierIssue.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "suppliers/supplier_issue/board.html", {"columns": columns})


@require_http_methods(["POST"])
def supplier_issue_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = SupplierIssueForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def supplier_issue_api_record(request, pk):
    record = SupplierIssue.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such supplier issue."}, status=404)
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
    form = SupplierIssueForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def supplier_issue_sheet(request, pk):
    record = get_object_or_404(SupplierIssue, pk=pk)
    return render(request, "suppliers/supplier_issue/sheet.html", {"record": record})
