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
from ..filters.invoice import filtered_queryset
from ..forms.invoice import InvoiceForm
from ..models import Invoice

PAGE_SIZE = 10


@require_GET
def invoice_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": Invoice.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "billing/invoice/list.html", context)


@require_http_methods(["GET", "POST"])
def invoice_create(request):
    if request.method == "POST":
        form = InvoiceForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Invoice {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = InvoiceForm(initial=request.GET.dict())
    return render(request, "billing/invoice/form.html", {"form": form, "record": None})


@require_GET
def invoice_detail(request, pk):
    record = get_object_or_404(Invoice, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Payment Receipts",
                "count": record.payment_receipt_items.count(),
                "list_url": "billing:payment_receipt_list",
                "create_url": "billing:payment_receipt_create",
            },
            {
                "title": "Credit Notes",
                "count": record.credit_note_items.count(),
                "list_url": "billing:credit_note_list",
                "create_url": "billing:credit_note_create",
            },
            {
                "title": "Charge Codes",
                "count": record.charge_code_items.count(),
                "list_url": "billing:charge_code_list",
                "create_url": "billing:charge_code_create",
            },
            {
                "title": "Freight Charges",
                "count": record.freight_charge_items.count(),
                "list_url": "billing:freight_charge_list",
                "create_url": "billing:freight_charge_create",
            },
            {
                "title": "Storage Charges",
                "count": record.storage_charge_items.count(),
                "list_url": "billing:storage_charge_list",
                "create_url": "billing:storage_charge_create",
            },
            {
                "title": "Expense Claims",
                "count": record.expense_claim_items.count(),
                "list_url": "billing:expense_claim_list",
                "create_url": "billing:expense_claim_create",
            },
            {
                "title": "Tax Rates",
                "count": record.tax_rate_items.count(),
                "list_url": "billing:tax_rate_list",
                "create_url": "billing:tax_rate_create",
            },
            {
                "title": "Payment Terms",
                "count": record.payment_term_items.count(),
                "list_url": "billing:payment_term_list",
                "create_url": "billing:payment_term_create",
            },
            {
                "title": "Dispute Cases",
                "count": record.dispute_case_items.count(),
                "list_url": "billing:dispute_case_list",
                "create_url": "billing:dispute_case_create",
            },
            {
                "title": "Budget Lines",
                "count": record.budget_line_items.count(),
                "list_url": "billing:budget_line_list",
                "create_url": "billing:budget_line_create",
            },
            {
                "title": "Collection Followups",
                "count": record.collection_followup_items.count(),
                "list_url": "billing:collection_followup_list",
                "create_url": "billing:collection_followup_create",
            },
        ],
    }
    return render(request, "billing/invoice/detail.html", context)


@require_http_methods(["GET", "POST"])
def invoice_update(request, pk):
    record = get_object_or_404(Invoice, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = InvoiceForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Invoice {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = InvoiceForm(instance=record)
    original = Invoice.objects.get(pk=pk)
    return render(request, "billing/invoice/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def invoice_delete(request, pk):
    record = get_object_or_404(Invoice, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Invoice {code} was deleted.")
        return redirect("billing:invoice_list")
    return render(request, "billing/invoice/delete.html", {"record": record})


@require_POST
def invoice_advance(request, pk):
    record = get_object_or_404(Invoice, pk=pk)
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
def invoice_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="invoice.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Customer ref",
        "Amount (₹)",
        "Tax (₹)",
        "Due date",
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
            record.customer_ref,
            record.amount_inr,
            record.tax_inr,
            record.due_date,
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
def invoice_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def invoice_print(request):
    return render(request, "billing/invoice/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def invoice_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in Invoice.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    amount_inr_stats = queryset.aggregate(
        filled=Count("amount_inr"),
        total=Sum("amount_inr"),
        average=Avg("amount_inr"),
        lowest=Min("amount_inr"),
        highest=Max("amount_inr"),
    )
    tax_inr_stats = queryset.aggregate(
        filled=Count("tax_inr"),
        total=Sum("tax_inr"),
        average=Avg("tax_inr"),
        lowest=Min("tax_inr"),
        highest=Max("tax_inr"),
    )
    due_date_stats = queryset.aggregate(
        filled=Count("due_date"),
        earliest=Min("due_date"),
        latest=Max("due_date"),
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
        "amount_inr_stats": amount_inr_stats,
        "tax_inr_stats": tax_inr_stats,
        "due_date_stats": due_date_stats,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "billing/invoice/report.html", context)



@require_POST
def invoice_clone(request, pk):
    record = get_object_or_404(Invoice, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while Invoice.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("billing:invoice_update", record.pk)


@require_POST
def invoice_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = Invoice.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("billing:invoice_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("billing:invoice_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("billing:invoice_bulk"),
            "list_url": reverse("billing:invoice_list"),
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
    return redirect("billing:invoice_list")



@require_http_methods(["GET", "POST"])
def invoice_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(Invoice, clean_cell(row.get("Status"))),
                "customer_ref": clean_cell(row.get("Customer ref")),
                "amount_inr": clean_cell(row.get("Amount (₹)")),
                "tax_inr": clean_cell(row.get("Tax (₹)")),
                "due_date": clean_cell(row.get("Due date")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = InvoiceForm(data)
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
            return redirect("billing:invoice_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import invoices",
        "errors": errors[:30],
        "list_url": reverse("billing:invoice_list"),
        "sample_url": reverse("billing:invoice_export"),
        "theme": "billing",
    })



@require_GET
def invoice_history(request, pk):
    record = get_object_or_404(Invoice, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("billing:invoice_list"),
        "theme": "billing",
    })


@require_GET
def invoice_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(Invoice.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("billing:invoice_list")
    return render(request, "billing/invoice/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def invoice_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in Invoice.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "billing/invoice/board.html", {"columns": columns})


@require_http_methods(["POST"])
def invoice_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = InvoiceForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def invoice_api_record(request, pk):
    record = Invoice.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such invoice."}, status=404)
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
    form = InvoiceForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def invoice_sheet(request, pk):
    record = get_object_or_404(Invoice, pk=pk)
    return render(request, "billing/invoice/sheet.html", {"record": record})
