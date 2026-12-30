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
from ..filters.regulatory_standard import filtered_queryset
from ..forms.regulatory_standard import RegulatoryStandardForm
from ..models import RegulatoryStandard

PAGE_SIZE = 10


@require_GET
def regulatory_standard_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": RegulatoryStandard.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "compliance/regulatory_standard/list.html", context)


@require_http_methods(["GET", "POST"])
def regulatory_standard_create(request):
    if request.method == "POST":
        form = RegulatoryStandardForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Regulatory Standard {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = RegulatoryStandardForm(initial=request.GET.dict())
    return render(request, "compliance/regulatory_standard/form.html", {"form": form, "record": None})


@require_GET
def regulatory_standard_detail(request, pk):
    record = get_object_or_404(RegulatoryStandard, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Audit Plans",
                "count": record.audit_plan_items.count(),
                "list_url": "compliance:audit_plan_list",
                "create_url": "compliance:audit_plan_create",
            },
            {
                "title": "Audit Findings",
                "count": record.audit_finding_items.count(),
                "list_url": "compliance:audit_finding_list",
                "create_url": "compliance:audit_finding_create",
            },
            {
                "title": "Corrective Actions",
                "count": record.corrective_action_items.count(),
                "list_url": "compliance:corrective_action_list",
                "create_url": "compliance:corrective_action_create",
            },
            {
                "title": "Standard Procedures",
                "count": record.standard_procedure_items.count(),
                "list_url": "compliance:standard_procedure_list",
                "create_url": "compliance:standard_procedure_create",
            },
            {
                "title": "Deviation Reports",
                "count": record.deviation_report_items.count(),
                "list_url": "compliance:deviation_report_list",
                "create_url": "compliance:deviation_report_create",
            },
            {
                "title": "Change Controls",
                "count": record.change_control_items.count(),
                "list_url": "compliance:change_control_list",
                "create_url": "compliance:change_control_create",
            },
            {
                "title": "Licence Records",
                "count": record.licence_record_items.count(),
                "list_url": "compliance:licence_record_list",
                "create_url": "compliance:licence_record_create",
            },
            {
                "title": "Training Attestations",
                "count": record.training_attestation_items.count(),
                "list_url": "compliance:training_attestation_list",
                "create_url": "compliance:training_attestation_create",
            },
            {
                "title": "Risk Assessments",
                "count": record.risk_assessment_items.count(),
                "list_url": "compliance:risk_assessment_list",
                "create_url": "compliance:risk_assessment_create",
            },
            {
                "title": "Sanitation Logs",
                "count": record.sanitation_log_items.count(),
                "list_url": "compliance:sanitation_log_list",
                "create_url": "compliance:sanitation_log_create",
            },
            {
                "title": "Pest Control Visits",
                "count": record.pest_control_visit_items.count(),
                "list_url": "compliance:pest_control_visit_list",
                "create_url": "compliance:pest_control_visit_create",
            },
        ],
    }
    return render(request, "compliance/regulatory_standard/detail.html", context)


@require_http_methods(["GET", "POST"])
def regulatory_standard_update(request, pk):
    record = get_object_or_404(RegulatoryStandard, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = RegulatoryStandardForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Regulatory Standard {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = RegulatoryStandardForm(instance=record)
    original = RegulatoryStandard.objects.get(pk=pk)
    return render(request, "compliance/regulatory_standard/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def regulatory_standard_delete(request, pk):
    record = get_object_or_404(RegulatoryStandard, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Regulatory Standard {code} was deleted.")
        return redirect("compliance:regulatory_standard_list")
    return render(request, "compliance/regulatory_standard/delete.html", {"record": record})


@require_POST
def regulatory_standard_advance(request, pk):
    record = get_object_or_404(RegulatoryStandard, pk=pk)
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
def regulatory_standard_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="regulatory_standard.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Authority name",
        "Version label",
        "Review date",
        "Mandatory",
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
            record.authority_name,
            record.version_label,
            record.review_date,
            record.mandatory,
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
def regulatory_standard_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def regulatory_standard_print(request):
    return render(request, "compliance/regulatory_standard/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def regulatory_standard_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in RegulatoryStandard.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    review_date_stats = queryset.aggregate(
        filled=Count("review_date"),
        earliest=Min("review_date"),
        latest=Max("review_date"),
    )
    mandatory_yes = queryset.filter(mandatory=True).count()
    mandatory_percent = round(mandatory_yes * 100 / total) if total else 0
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
        "review_date_stats": review_date_stats,
        "mandatory_yes": mandatory_yes,
        "mandatory_percent": mandatory_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "compliance/regulatory_standard/report.html", context)



@require_POST
def regulatory_standard_clone(request, pk):
    record = get_object_or_404(RegulatoryStandard, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while RegulatoryStandard.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "DRAFT"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("compliance:regulatory_standard_update", record.pk)


@require_POST
def regulatory_standard_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = RegulatoryStandard.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("compliance:regulatory_standard_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("compliance:regulatory_standard_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("compliance:regulatory_standard_bulk"),
            "list_url": reverse("compliance:regulatory_standard_list"),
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
    return redirect("compliance:regulatory_standard_list")



@require_http_methods(["GET", "POST"])
def regulatory_standard_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(RegulatoryStandard, clean_cell(row.get("Status"))),
                "authority_name": clean_cell(row.get("Authority name")),
                "version_label": clean_cell(row.get("Version label")),
                "review_date": clean_cell(row.get("Review date")),
                "mandatory": clean_cell(row.get("Mandatory")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = RegulatoryStandardForm(data)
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
            return redirect("compliance:regulatory_standard_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import regulatory standards",
        "errors": errors[:30],
        "list_url": reverse("compliance:regulatory_standard_list"),
        "sample_url": reverse("compliance:regulatory_standard_export"),
        "theme": "compliance",
    })



@require_GET
def regulatory_standard_history(request, pk):
    record = get_object_or_404(RegulatoryStandard, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("compliance:regulatory_standard_list"),
        "theme": "compliance",
    })


@require_GET
def regulatory_standard_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(RegulatoryStandard.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("compliance:regulatory_standard_list")
    return render(request, "compliance/regulatory_standard/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def regulatory_standard_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in RegulatoryStandard.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "compliance/regulatory_standard/board.html", {"columns": columns})


@require_http_methods(["POST"])
def regulatory_standard_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = RegulatoryStandardForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def regulatory_standard_api_record(request, pk):
    record = RegulatoryStandard.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such regulatory standard."}, status=404)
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
    form = RegulatoryStandardForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def regulatory_standard_sheet(request, pk):
    record = get_object_or_404(RegulatoryStandard, pk=pk)
    return render(request, "compliance/regulatory_standard/sheet.html", {"record": record})
