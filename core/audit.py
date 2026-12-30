from .models import ChangeLog

SKIP = {"id"}


def log(request, record, action, before=None):
    """Store an entry; `before` is the record's earlier as_dict() for updates."""
    changes = []
    if before is not None:
        for name, value in record.as_dict().items():
            if name not in SKIP and before.get(name) != value:
                field = record._meta.get_field(name)
                changes.append({"field": str(field.verbose_name), "old": str(before.get(name)), "new": str(value)})
    ChangeLog.objects.create(
        model_label=record._meta.label, object_id=record.pk, record_text=str(record)[:220],
        action=action, changes=changes, user=request.user,
    )


def history_for(record):
    return ChangeLog.objects.filter(model_label=record._meta.label, object_id=record.pk).select_related("user")[:100]
