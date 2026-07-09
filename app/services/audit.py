from app.models.audit_log import AuditLog


def add_audit_log(
    db,
    action: str,
    actor_type: str,
    actor_id: str,
    target_type: str,
    target_id: str,
    changes: dict,
    ip: str | None = None,
    user_agent: str | None = None,
):
    audit_log = AuditLog(
        action=action,
        actor_type=actor_type,
        actor_id=actor_id,
        target_type=target_type,
        target_id=str(target_id),
        changes=changes,
        ip=ip,
        user_agent=user_agent,
    )
    db.add(audit_log)
    return audit_log