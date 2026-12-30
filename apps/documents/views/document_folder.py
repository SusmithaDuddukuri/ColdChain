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
from ..filters.document_folder import filtered_queryset
from ..forms.document_folder import DocumentFolderForm
from ..models import DocumentFolder

PAGE_SIZE = 10


@require_GET
def document_folder_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": DocumentFolder.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "documents/document_folder/list.html", context)


@require_http_methods(["GET", "POST"])
def document_folder_create(request):
    if request.method == "POST":
        form = DocumentFolderForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Document Folder {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = DocumentFolderForm(initial=request.GET.dict())
    return render(request, "documents/document_folder/form.html", {"form": form, "record": None})


@require_GET
def document_folder_detail(request, pk):
    record = get_object_or_404(DocumentFolder, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Contract Files",
                "count": record.contract_file_items.count(),
                "list_url": "documents:contract_file_list",
                "create_url": "documents:contract_file_create",
            },
            {
                "title": "Shipping Labels",
                "count": record.shipping_label_items.count(),
                "list_url": "documents:shipping_label_list",
                "create_url": "documents:shipping_label_create",
            },
            {
                "title": "Manifests",
                "count": record.manifest_items.count(),
                "list_url": "documents:manifest_list",
                "create_url": "documents:manifest_create",
            },
            {
                "title": "Certificate Of Analysises",
                "count": record.certificate_of_analysis_items.count(),
                "list_url": "documents:certificate_of_analysis_list",
                "create_url": "documents:certificate_of_analysis_create",
            },
            {
                "title": "Insurance Policies",
                "count": record.insurance_policy_items.count(),
                "list_url": "documents:insurance_policy_list",
                "create_url": "documents:insurance_policy_create",
            },
            {
                "title": "Import Licences",
                "count": record.import_licence_items.count(),
                "list_url": "documents:import_licence_list",
                "create_url": "documents:import_licence_create",
            },
            {
                "title": "Template Documents",
                "count": record.template_document_items.count(),
                "list_url": "documents:template_document_list",
                "create_url": "documents:template_document_create",
            },
            {
                "title": "Archive Boxes",
                "count": record.archive_box_items.count(),
                "list_url": "documents:archive_box_list",
                "create_url": "documents:archive_box_create",
            },
            {
                "title": "Signature Requests",
                "count": record.signature_request_items.count(),
                "list_url": "documents:signature_request_list",
                "create_url": "documents:signature_request_create",
            },
            {
                "title": "Policy Acknowledgements",
                "count": record.policy_acknowledgement_items.count(),
                "list_url": "documents:policy_acknowledgement_list",
                "create_url": "documents:policy_acknowledgement_create",
            },
            {
                "title": "Attachments",
                "count": record.attachment_items.count(),
                "list_url": "documents:attachment_list",
                "create_url": "documents:attachment_create",
            },
        ],
    }
    return render(request, "documents/document_folder/detail.html", context)


@require_http_methods(["GET", "POST"])
def document_folder_update(request, pk):
    record = get_object_or_404(DocumentFolder, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = DocumentFolderForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Document Folder {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = DocumentFolderForm(instance=record)
    original = DocumentFolder.objects.get(pk=pk)
    return render(request, "documents/document_folder/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def document_folder_delete(request, pk):
    record = get_object_or_404(DocumentFolder, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Document Folder {code} was deleted.")
        return redirect("documents:document_folder_list")
    return render(request, "documents/document_folder/delete.html", {"record": record})


@require_POST
def document_folder_advance(request, pk):
    record = get_object_or_404(DocumentFolder, pk=pk)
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
def document_folder_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="document_folder.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Folder path",
        "Owner team",
        "Retention years",
        "Restricted",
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
            record.folder_path,
            record.owner_team,
            record.retention_years,
            record.restricted,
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
def document_folder_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def document_folder_print(request):
    return render(request, "documents/document_folder/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def document_folder_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in DocumentFolder.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    retention_years_stats = queryset.aggregate(
        filled=Count("retention_years"),
        total=Sum("retention_years"),
        average=Avg("retention_years"),
        lowest=Min("retention_years"),
        highest=Max("retention_years"),
    )
    restricted_yes = queryset.filter(restricted=True).count()
    restricted_percent = round(restricted_yes * 100 / total) if total else 0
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
        "retention_years_stats": retention_years_stats,
        "restricted_yes": restricted_yes,
        "restricted_percent": restricted_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "documents/document_folder/report.html", context)



@require_POST
def document_folder_clone(request, pk):
    record = get_object_or_404(DocumentFolder, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while DocumentFolder.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("documents:document_folder_update", record.pk)


@require_POST
def document_folder_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = DocumentFolder.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("documents:document_folder_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("documents:document_folder_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("documents:document_folder_bulk"),
            "list_url": reverse("documents:document_folder_list"),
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
    return redirect("documents:document_folder_list")



@require_http_methods(["GET", "POST"])
def document_folder_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(DocumentFolder, clean_cell(row.get("Status"))),
                "folder_path": clean_cell(row.get("Folder path")),
                "owner_team": clean_cell(row.get("Owner team")),
                "retention_years": clean_cell(row.get("Retention years")),
                "restricted": clean_cell(row.get("Restricted")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = DocumentFolderForm(data)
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
            return redirect("documents:document_folder_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import document folders",
        "errors": errors[:30],
        "list_url": reverse("documents:document_folder_list"),
        "sample_url": reverse("documents:document_folder_export"),
        "theme": "documents",
    })



@require_GET
def document_folder_history(request, pk):
    record = get_object_or_404(DocumentFolder, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("documents:document_folder_list"),
        "theme": "documents",
    })


@require_GET
def document_folder_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(DocumentFolder.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("documents:document_folder_list")
    return render(request, "documents/document_folder/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def document_folder_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in DocumentFolder.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "documents/document_folder/board.html", {"columns": columns})


@require_http_methods(["POST"])
def document_folder_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = DocumentFolderForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def document_folder_api_record(request, pk):
    record = DocumentFolder.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such document folder."}, status=404)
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
    form = DocumentFolderForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def document_folder_sheet(request, pk):
    record = get_object_or_404(DocumentFolder, pk=pk)
    return render(request, "documents/document_folder/sheet.html", {"record": record})
