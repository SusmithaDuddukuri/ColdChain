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
from ..filters.notification_channel import filtered_queryset
from ..forms.notification_channel import NotificationChannelForm
from ..models import NotificationChannel

PAGE_SIZE = 10


@require_GET
def notification_channel_list(request):
    queryset = filtered_queryset(request.GET)
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    sort_params = params.copy()
    sort_params.pop("sort", None)
    context = {
        "page": page,
        "total": queryset.count(),
        "statuses": NotificationChannel.Status.choices,
        "query": params.urlencode(),
        "sort_query": sort_params.urlencode(),
        "sort": request.GET.get("sort", ""),
    }
    return render(request, "notifications/notification_channel/list.html", context)


@require_http_methods(["GET", "POST"])
def notification_channel_create(request):
    if request.method == "POST":
        form = NotificationChannelForm(request.POST)
        if form.is_valid():
            record = form.save()
            log(request, record, "created")
            messages.success(request, f"Notification Channel {record.code} was created.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = NotificationChannelForm(initial=request.GET.dict())
    return render(request, "notifications/notification_channel/form.html", {"form": form, "record": None})


@require_GET
def notification_channel_detail(request, pk):
    record = get_object_or_404(NotificationChannel, pk=pk)
    context = {
        "record": record,
        "related": [
            {
                "title": "Message Templates",
                "count": record.message_template_items.count(),
                "list_url": "notifications:message_template_list",
                "create_url": "notifications:message_template_create",
            },
            {
                "title": "Email Dispatches",
                "count": record.email_dispatch_items.count(),
                "list_url": "notifications:email_dispatch_list",
                "create_url": "notifications:email_dispatch_create",
            },
            {
                "title": "Sms Dispatches",
                "count": record.sms_dispatch_items.count(),
                "list_url": "notifications:sms_dispatch_list",
                "create_url": "notifications:sms_dispatch_create",
            },
            {
                "title": "Push Dispatches",
                "count": record.push_dispatch_items.count(),
                "list_url": "notifications:push_dispatch_list",
                "create_url": "notifications:push_dispatch_create",
            },
            {
                "title": "Escalation Matrixes",
                "count": record.escalation_matrix_items.count(),
                "list_url": "notifications:escalation_matrix_list",
                "create_url": "notifications:escalation_matrix_create",
            },
            {
                "title": "Subscription Preferences",
                "count": record.subscription_preference_items.count(),
                "list_url": "notifications:subscription_preference_list",
                "create_url": "notifications:subscription_preference_create",
            },
            {
                "title": "Broadcast Notices",
                "count": record.broadcast_notice_items.count(),
                "list_url": "notifications:broadcast_notice_list",
                "create_url": "notifications:broadcast_notice_create",
            },
            {
                "title": "On Call Schedules",
                "count": record.on_call_schedule_items.count(),
                "list_url": "notifications:on_call_schedule_list",
                "create_url": "notifications:on_call_schedule_create",
            },
            {
                "title": "Reminder Tasks",
                "count": record.reminder_task_items.count(),
                "list_url": "notifications:reminder_task_list",
                "create_url": "notifications:reminder_task_create",
            },
            {
                "title": "Webhook Endpoints",
                "count": record.webhook_endpoint_items.count(),
                "list_url": "notifications:webhook_endpoint_list",
                "create_url": "notifications:webhook_endpoint_create",
            },
            {
                "title": "Delivery Failures",
                "count": record.delivery_failure_items.count(),
                "list_url": "notifications:delivery_failure_list",
                "create_url": "notifications:delivery_failure_create",
            },
        ],
    }
    return render(request, "notifications/notification_channel/detail.html", context)


@require_http_methods(["GET", "POST"])
def notification_channel_update(request, pk):
    record = get_object_or_404(NotificationChannel, pk=pk)
    before = record.as_dict()
    if request.method == "POST":
        form = NotificationChannelForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            log(request, record, "updated", before)
            messages.success(request, f"Notification Channel {record.code} was updated.")
            return redirect(record)
        messages.error(request, "Please fix the highlighted fields.")
    else:
        form = NotificationChannelForm(instance=record)
    original = NotificationChannel.objects.get(pk=pk)
    return render(request, "notifications/notification_channel/form.html", {"form": form, "record": original})


@require_http_methods(["GET", "POST"])
def notification_channel_delete(request, pk):
    record = get_object_or_404(NotificationChannel, pk=pk)
    if request.method == "POST":
        code = record.code
        try:
            with transaction.atomic():
                log(request, record, "deleted")
                record.delete()
        except ProtectedError:
            messages.error(request, f"{code} still has linked records. Delete or move those first.")
            return redirect(record)
        messages.success(request, f"Notification Channel {code} was deleted.")
        return redirect("notifications:notification_channel_list")
    return render(request, "notifications/notification_channel/delete.html", {"record": record})


@require_POST
def notification_channel_advance(request, pk):
    record = get_object_or_404(NotificationChannel, pk=pk)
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
def notification_channel_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="notification_channel.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Code",
        "Name",
        "Status",
        "Provider name",
        "Sender id",
        "Daily limit",
        "Enabled",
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
            record.provider_name,
            record.sender_id,
            record.daily_limit,
            record.enabled,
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
def notification_channel_api(request):
    """Read-only JSON feed of the filtered records."""
    records = [record.as_dict() for record in filtered_queryset(request.GET)[:200]]
    return JsonResponse({"count": len(records), "results": records})


@require_GET
def notification_channel_print(request):
    return render(request, "notifications/notification_channel/print.html", {"records": filtered_queryset(request.GET)[:500]})



@require_GET
def notification_channel_report(request):
    queryset = filtered_queryset(request.GET)
    total = queryset.count()
    by_status = []
    for value, text in NotificationChannel.Status.choices:
        count = queryset.filter(status=value).count()
        by_status.append({"value": value, "label": text, "count": count, "percent": round(count * 100 / total) if total else 0})
    daily_limit_stats = queryset.aggregate(
        filled=Count("daily_limit"),
        total=Sum("daily_limit"),
        average=Avg("daily_limit"),
        lowest=Min("daily_limit"),
        highest=Max("daily_limit"),
    )
    enabled_yes = queryset.filter(enabled=True).count()
    enabled_percent = round(enabled_yes * 100 / total) if total else 0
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
        "daily_limit_stats": daily_limit_stats,
        "enabled_yes": enabled_yes,
        "enabled_percent": enabled_percent,
        "priority_rank_stats": priority_rank_stats,
        "review_on_stats": review_on_stats,
    }
    return render(request, "notifications/notification_channel/report.html", context)



@require_POST
def notification_channel_clone(request, pk):
    record = get_object_or_404(NotificationChannel, pk=pk)
    base = record.code[:32]
    code, number = f"{base}-COPY", 1
    while NotificationChannel.objects.filter(code=code).exists():
        number += 1
        code = f"{base}-COPY{number}"
    record.pk = None
    record._state.adding = True
    record.code = code
    record.status = "ACTIVE"
    record.save()
    log(request, record, "cloned")
    messages.success(request, f"Copy created as {record.code}. Edit the details below.")
    return redirect("notifications:notification_channel_update", record.pk)


@require_POST
def notification_channel_bulk(request):
    ids = [value for value in request.POST.getlist("ids") if value.isdigit()]
    action = request.POST.get("action", "")
    records = NotificationChannel.objects.filter(pk__in=ids)
    if action == "compare":
        return redirect(reverse("notifications:notification_channel_compare") + "?ids=" + ",".join(ids))
    if not ids or action not in ("advance", "delete"):
        messages.info(request, "Select at least one record and an action.")
        return redirect("notifications:notification_channel_list")
    if action == "delete" and request.POST.get("confirmed") != "yes":
        return render(request, "partials/bulk_confirm.html", {
            "records": records,
            "action_url": reverse("notifications:notification_channel_bulk"),
            "list_url": reverse("notifications:notification_channel_list"),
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
    return redirect("notifications:notification_channel_list")



@require_http_methods(["GET", "POST"])
def notification_channel_import(request):
    errors = []
    if request.method == "POST":
        rows, errors = read_csv(request.FILES.get("file"))
        forms = []
        seen_codes = set()
        for line, row in enumerate(rows, start=2):
            data = {
                "code": clean_cell(row.get("Code")),
                "name": clean_cell(row.get("Name")),
                "status": status_value(NotificationChannel, clean_cell(row.get("Status"))),
                "provider_name": clean_cell(row.get("Provider name")),
                "sender_id": clean_cell(row.get("Sender id")),
                "daily_limit": clean_cell(row.get("Daily limit")),
                "enabled": clean_cell(row.get("Enabled")),
                "owner_name": clean_cell(row.get("Owner name")),
                "priority_rank": clean_cell(row.get("Priority rank")),
                "review_on": clean_cell(row.get("Review on")),
                "reference_url": clean_cell(row.get("Reference url")),
                "notes": clean_cell(row.get("Notes")),
            }
            form = NotificationChannelForm(data)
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
            return redirect("notifications:notification_channel_list")
        if not errors:
            errors.append("The file has no data rows.")
    return render(request, "partials/import.html", {
        "title": "Import notification channels",
        "errors": errors[:30],
        "list_url": reverse("notifications:notification_channel_list"),
        "sample_url": reverse("notifications:notification_channel_export"),
        "theme": "notifications",
    })



@require_GET
def notification_channel_history(request, pk):
    record = get_object_or_404(NotificationChannel, pk=pk)
    return render(request, "partials/history.html", {
        "record": record,
        "entries": history_for(record),
        "list_url": reverse("notifications:notification_channel_list"),
        "theme": "notifications",
    })


@require_GET
def notification_channel_compare(request):
    ids = [value for value in request.GET.get("ids", "").split(",") if value.isdigit()]
    records = list(NotificationChannel.objects.filter(pk__in=ids[:2]))
    if len(records) != 2:
        messages.info(request, "Select exactly two records to compare.")
        return redirect("notifications:notification_channel_list")
    return render(request, "notifications/notification_channel/compare.html", {"first": records[0], "second": records[1]})



@require_GET
def notification_channel_board(request):
    queryset = filtered_queryset(request.GET)
    columns = []
    for value, text in NotificationChannel.Status.choices:
        matching = queryset.filter(status=value)
        columns.append({"value": value, "label": text, "count": matching.count(), "records": matching[:25]})
    return render(request, "notifications/notification_channel/board.html", {"columns": columns})


@require_http_methods(["POST"])
def notification_channel_api_create(request):
    data = read_json(request)
    if data is None:
        return JsonResponse({"error": "Send a JSON object."}, status=400)
    form = NotificationChannelForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "created")
    return JsonResponse(record.as_dict(), status=201)


@require_http_methods(["GET", "PATCH", "DELETE"])
def notification_channel_api_record(request, pk):
    record = NotificationChannel.objects.filter(pk=pk).first()
    if record is None:
        return JsonResponse({"error": "No such notification channel."}, status=404)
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
    form = NotificationChannelForm(merged, instance=record)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors}, status=400)
    record = form.save()
    log(request, record, "updated", before)
    return JsonResponse(record.as_dict())



@require_GET
def notification_channel_sheet(request, pk):
    record = get_object_or_404(NotificationChannel, pk=pk)
    return render(request, "notifications/notification_channel/sheet.html", {"record": record})
