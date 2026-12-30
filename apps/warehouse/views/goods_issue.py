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
from ..filters.goods_issue import filtered_queryset
from ..forms.goods_issue import GoodsIssueForm
from ..models import GoodsIssue, Warehouse

PAGE_SIZE = 10


@require_GET
def goods_issue_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": GoodsIssue.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "warehouse/goods_issue/list.html", context)


@require_http_methods(["GET", "POST"])
def goods_issue_create(request):
    if request.method == "POST":
        form = GoodsIssueForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Goods Issue {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = GoodsIssueForm(initial=request.GET.dict())
    return render(request, "warehouse/goods_issue/form.html", {"form": form, "record": None})


@require_GET
def goods_issue_detail(request, pk):
    record = get_object_or_404(GoodsIssue, pk=pk)
    context = {
        "record": record,
    }
    return render(request, "warehouse/goods_issue/detail.html", context)


@require_http_methods(["GET", "POST"])
def goods_issue_update(request, pk):
    record = get_object_or_404(GoodsIssue, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = GoodsIssueForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Goods Issue {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = GoodsIssueForm(instance=record)
    original = GoodsIssue.objects.get(pk=pk)
    return render(request, "warehouse/goods_issue/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def goods_issue_delete(request, pk):
    record = get_object_or_404(GoodsIssue, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Goods Issue {code} was deleted.")
        return redirect("warehouse:goods_issue_list")
    return render(request, "warehouse/goods_issue/delete.html", {"record": record})


@require_POST
def goods_issue_advance(request, pk):
    record = get_object_or_404(GoodsIssue, pk=pk)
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
def goods_issue_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="goods_issue.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Customer ref",
        "Pallet count",
        "Loading temp (°C)",
        "Seal number",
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
            record.customer_ref,
            record.pallet_count,
            record.loading_temp_c,
            record.seal_number,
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
def goods_issue_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def goods_issue_print(request):
    return render(request, "warehouse/goods_issue/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def goods_issue_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in GoodsIssue.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    pallet_count_stats = queryset.aggregate(
        filled=Count("pallet_count"),
        total=Sum("pallet_count"),
        average=Avg("pallet_count"),
        lowest=Min("pallet_count"),
        highest=Max("pallet_count"),
    )
    loading_temp_c_stats = queryset.aggregate(
        filled=Count("loading_temp_c"),
        total=Sum("loading_temp_c"),
        average=Avg("loading_temp_c"),
        lowest=Min("loading_temp_c"),
        highest=Max("loading_temp_c"),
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
        "pallet_count_stats": pallet_count_stats,
        "loading_temp_c_stats": loading_temp_c_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "warehouse/goods_issue/report.html", context)



@require_POST
def goods_issue_clone(request, pk):
    record = get_object_or_404(GoodsIssue, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while GoodsIssue.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("warehouse:goods_issue_update", record.pk)


@require_POST
def goods_issue_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = GoodsIssue.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("warehouse:goods_issue_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("warehouse:goods_issue_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("warehouse:goods_issue_bulk"),
            "list_url": reverse("warehouse:goods_issue_list"),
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
    return redirect("warehouse:goods_issue_list")



@require_http_methods(["GET", "POST"])
def goods_issue_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(GoodsIssue, clean_cell(row.get("Status"))),
                "customer_ref": clean_cell(row.get("Customer ref")),
                "pallet_count": clean_cell(row.get("Pallet count")),
                "loading_temp_c": clean_cell(row.get("Loading temp (°C)")),
                "seal_number": clean_cell(row.get("Seal number")),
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
            form = GoodsIssueForm(data)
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
            return redirect("warehouse:goods_issue_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import goods issues",
        "errors": errors[:30],
        "list_url": reverse("warehouse:goods_issue_list"),
        "sample_url": reverse("warehouse:goods_issue_export"),
        "theme": "warehouse",
    })



@require_GET
def goods_issue_history(request, pk):
    record = get_object_or_404(GoodsIssue, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("warehouse:goods_issue_list"),
        "theme": "warehouse",
    })


@require_GET
def goods_issue_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(GoodsIssue.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("warehouse:goods_issue_list")
    return render(request, "warehouse/goods_issue/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def goods_issue_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in GoodsIssue.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "warehouse/goods_issue/board.html", {"columns": columns})


@require_http_methods(["POST"])
def goods_issue_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = GoodsIssueForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def goods_issue_api_record(request, pk):
    record = GoodsIssue.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such goods issue."}, status=404)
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
    form = GoodsIssueForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def goods_issue_sheet(request, pk):
    record = get_object_or_404(GoodsIssue, pk=pk)
    return render(request, "warehouse/goods_issue/sheet.html", {"record": record})
