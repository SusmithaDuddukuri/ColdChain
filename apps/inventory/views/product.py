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
from ..filters.product import filtered_queryset
from ..forms.product import ProductForm
from ..models import Product

PAGE_SIZE = 10


@require_GET
def product_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": Product.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "inventory/product/list.html", context)


@require_http_methods(["GET", "POST"])
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Product {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = ProductForm(initial=request.GET.dict())
    return render(request, "inventory/product/form.html", {"form": form, "record": None})


@require_GET
def product_detail(request, pk):
    record = get_object_or_404(Product, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Product Batches",
                "count": record.product_batch_items.count(),
                "list_url": "inventory:product_batch_list",
                "create_url": "inventory:product_batch_create",
            },
            {
                "title": "Serial Units",
                "count": record.serial_unit_items.count(),
                "list_url": "inventory:serial_unit_list",
                "create_url": "inventory:serial_unit_create",
            },
            {
                "title": "Stock Levels",
                "count": record.stock_level_items.count(),
                "list_url": "inventory:stock_level_list",
                "create_url": "inventory:stock_level_create",
            },
            {
                "title": "Reorder Rules",
                "count": record.reorder_rule_items.count(),
                "list_url": "inventory:reorder_rule_list",
                "create_url": "inventory:reorder_rule_create",
            },
            {
                "title": "Expiry Alerts",
                "count": record.expiry_alert_items.count(),
                "list_url": "inventory:expiry_alert_list",
                "create_url": "inventory:expiry_alert_create",
            },
            {
                "title": "Recall Notices",
                "count": record.recall_notice_items.count(),
                "list_url": "inventory:recall_notice_list",
                "create_url": "inventory:recall_notice_create",
            },
            {
                "title": "Packaging Types",
                "count": record.packaging_type_items.count(),
                "list_url": "inventory:packaging_type_list",
                "create_url": "inventory:packaging_type_create",
            },
            {
                "title": "Unit Conversions",
                "count": record.unit_conversion_items.count(),
                "list_url": "inventory:unit_conversion_list",
                "create_url": "inventory:unit_conversion_create",
            },
            {
                "title": "Stock Adjustments",
                "count": record.stock_adjustment_items.count(),
                "list_url": "inventory:stock_adjustment_list",
                "create_url": "inventory:stock_adjustment_create",
            },
            {
                "title": "Disposal Records",
                "count": record.disposal_record_items.count(),
                "list_url": "inventory:disposal_record_list",
                "create_url": "inventory:disposal_record_create",
            },
            {
                "title": "Quarantine Holds",
                "count": record.quarantine_hold_items.count(),
                "list_url": "inventory:quarantine_hold_list",
                "create_url": "inventory:quarantine_hold_create",
            },
        ],
    }
    return render(request, "inventory/product/detail.html", context)


@require_http_methods(["GET", "POST"])
def product_update(request, pk):
    record = get_object_or_404(Product, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = ProductForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Product {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = ProductForm(instance=record)
    original = Product.objects.get(pk=pk)
    return render(request, "inventory/product/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def product_delete(request, pk):
    record = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Product {code} was deleted.")
        return redirect("inventory:product_list")
    return render(request, "inventory/product/delete.html", {"record": record})


@require_POST
def product_advance(request, pk):
    record = get_object_or_404(Product, pk=pk)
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
def product_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="product.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Category name",
        "Unit name",
        "Min storage (°C)",
        "Max storage (°C)",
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
            record.category_name,
            record.unit_name,
            record.min_storage_c,
            record.max_storage_c,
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
def product_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def product_print(request):
    return render(request, "inventory/product/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def product_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in Product.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    min_storage_c_stats = queryset.aggregate(
        filled=Count("min_storage_c"),
        total=Sum("min_storage_c"),
        average=Avg("min_storage_c"),
        lowest=Min("min_storage_c"),
        highest=Max("min_storage_c"),
    )
    max_storage_c_stats = queryset.aggregate(
        filled=Count("max_storage_c"),
        total=Sum("max_storage_c"),
        average=Avg("max_storage_c"),
        lowest=Min("max_storage_c"),
        highest=Max("max_storage_c"),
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
        "min_storage_c_stats": min_storage_c_stats,
        "max_storage_c_stats": max_storage_c_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "inventory/product/report.html", context)



@require_POST
def product_clone(request, pk):
    record = get_object_or_404(Product, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while Product.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("inventory:product_update", record.pk)


@require_POST
def product_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = Product.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("inventory:product_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("inventory:product_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("inventory:product_bulk"),
            "list_url": reverse("inventory:product_list"),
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
    return redirect("inventory:product_list")



@require_http_methods(["GET", "POST"])
def product_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(Product, clean_cell(row.get("Status"))),
                "category_name": clean_cell(row.get("Category name")),
                "unit_name": clean_cell(row.get("Unit name")),
                "min_storage_c": clean_cell(row.get("Min storage (°C)")),
                "max_storage_c": clean_cell(row.get("Max storage (°C)")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = ProductForm(data)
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
            return redirect("inventory:product_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import products",
        "errors": errors[:30],
        "list_url": reverse("inventory:product_list"),
        "sample_url": reverse("inventory:product_export"),
        "theme": "inventory",
    })



@require_GET
def product_history(request, pk):
    record = get_object_or_404(Product, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("inventory:product_list"),
        "theme": "inventory",
    })


@require_GET
def product_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(Product.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("inventory:product_list")
    return render(request, "inventory/product/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def product_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in Product.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "inventory/product/board.html", {"columns": columns})


@require_http_methods(["POST"])
def product_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = ProductForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def product_api_record(request, pk):
    record = Product.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such product."}, status=404)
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
    form = ProductForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def product_sheet(request, pk):
    record = get_object_or_404(Product, pk=pk)
    return render(request, "inventory/product/sheet.html", {"record": record})
