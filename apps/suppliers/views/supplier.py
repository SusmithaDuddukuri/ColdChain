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
from ..filters.supplier import filtered_queryset
from ..forms.supplier import SupplierForm
from ..models import Supplier

PAGE_SIZE = 10


@require_GET
def supplier_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": Supplier.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "suppliers/supplier/list.html", context)


@require_http_methods(["GET", "POST"])
def supplier_create(request):
    if request.method == "POST":
        form = SupplierForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Supplier {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SupplierForm(initial=request.GET.dict())
    return render(request, "suppliers/supplier/form.html", {"form": form, "record": None})


@require_GET
def supplier_detail(request, pk):
    record = get_object_or_404(Supplier, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Supplier Contracts",
                "count": record.supplier_contract_items.count(),
                "list_url": "suppliers:supplier_contract_list",
                "create_url": "suppliers:supplier_contract_create",
            },
            {
                "title": "Purchase Requests",
                "count": record.purchase_request_items.count(),
                "list_url": "suppliers:purchase_request_list",
                "create_url": "suppliers:purchase_request_create",
            },
            {
                "title": "Purchase Orders",
                "count": record.purchase_order_items.count(),
                "list_url": "suppliers:purchase_order_list",
                "create_url": "suppliers:purchase_order_create",
            },
            {
                "title": "Supplier Quotations",
                "count": record.supplier_quotation_items.count(),
                "list_url": "suppliers:supplier_quotation_list",
                "create_url": "suppliers:supplier_quotation_create",
            },
            {
                "title": "Supplier Audits",
                "count": record.supplier_audit_items.count(),
                "list_url": "suppliers:supplier_audit_list",
                "create_url": "suppliers:supplier_audit_create",
            },
            {
                "title": "Dry Ice Orders",
                "count": record.dry_ice_order_items.count(),
                "list_url": "suppliers:dry_ice_order_list",
                "create_url": "suppliers:dry_ice_order_create",
            },
            {
                "title": "Coolant Stocks",
                "count": record.coolant_stock_items.count(),
                "list_url": "suppliers:coolant_stock_list",
                "create_url": "suppliers:coolant_stock_create",
            },
            {
                "title": "Packaging Orders",
                "count": record.packaging_order_items.count(),
                "list_url": "suppliers:packaging_order_list",
                "create_url": "suppliers:packaging_order_create",
            },
            {
                "title": "Vendor Invoices",
                "count": record.vendor_invoice_items.count(),
                "list_url": "suppliers:vendor_invoice_list",
                "create_url": "suppliers:vendor_invoice_create",
            },
            {
                "title": "Supplier Scorecards",
                "count": record.supplier_scorecard_items.count(),
                "list_url": "suppliers:supplier_scorecard_list",
                "create_url": "suppliers:supplier_scorecard_create",
            },
            {
                "title": "Supplier Issues",
                "count": record.supplier_issue_items.count(),
                "list_url": "suppliers:supplier_issue_list",
                "create_url": "suppliers:supplier_issue_create",
            },
        ],
    }
    return render(request, "suppliers/supplier/detail.html", context)


@require_http_methods(["GET", "POST"])
def supplier_update(request, pk):
    record = get_object_or_404(Supplier, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = SupplierForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Supplier {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = SupplierForm(instance=record)
    original = Supplier.objects.get(pk=pk)
    return render(request, "suppliers/supplier/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def supplier_delete(request, pk):
    record = get_object_or_404(Supplier, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Supplier {code} was deleted.")
        return redirect("suppliers:supplier_list")
    return render(request, "suppliers/supplier/delete.html", {"record": record})


@require_POST
def supplier_advance(request, pk):
    record = get_object_or_404(Supplier, pk=pk)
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
def supplier_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="supplier.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Gst number",
        "Contact email",
        "City",
        "Rating stars",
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
            record.gst_number,
            record.contact_email,
            record.city,
            record.rating_stars,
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
def supplier_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def supplier_print(request):
    return render(request, "suppliers/supplier/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def supplier_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in Supplier.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    rating_stars_stats = queryset.aggregate(
        filled=Count("rating_stars"),
        total=Sum("rating_stars"),
        average=Avg("rating_stars"),
        lowest=Min("rating_stars"),
        highest=Max("rating_stars"),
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
        "rating_stars_stats": rating_stars_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "suppliers/supplier/report.html", context)



@require_POST
def supplier_clone(request, pk):
    record = get_object_or_404(Supplier, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while Supplier.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("suppliers:supplier_update", record.pk)


@require_POST
def supplier_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = Supplier.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("suppliers:supplier_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("suppliers:supplier_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("suppliers:supplier_bulk"),
            "list_url": reverse("suppliers:supplier_list"),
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
    return redirect("suppliers:supplier_list")



@require_http_methods(["GET", "POST"])
def supplier_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(Supplier, clean_cell(row.get("Status"))),
                "gst_number": clean_cell(row.get("Gst number")),
                "contact_email": clean_cell(row.get("Contact email")),
                "city": clean_cell(row.get("City")),
                "rating_stars": clean_cell(row.get("Rating stars")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = SupplierForm(data)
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
            return redirect("suppliers:supplier_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import suppliers",
        "errors": errors[:30],
        "list_url": reverse("suppliers:supplier_list"),
        "sample_url": reverse("suppliers:supplier_export"),
        "theme": "suppliers",
    })



@require_GET
def supplier_history(request, pk):
    record = get_object_or_404(Supplier, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("suppliers:supplier_list"),
        "theme": "suppliers",
    })


@require_GET
def supplier_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(Supplier.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("suppliers:supplier_list")
    return render(request, "suppliers/supplier/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def supplier_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in Supplier.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "suppliers/supplier/board.html", {"columns": columns})


@require_http_methods(["POST"])
def supplier_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = SupplierForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def supplier_api_record(request, pk):
    record = Supplier.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such supplier."}, status=404)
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
    form = SupplierForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def supplier_sheet(request, pk):
    record = get_object_or_404(Supplier, pk=pk)
    return render(request, "suppliers/supplier/sheet.html", {"record": record})
