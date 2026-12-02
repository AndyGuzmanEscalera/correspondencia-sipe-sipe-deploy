"""Vinculación por CI: biometric user_id ↔ employees.document_number.

Solo escribe en `biometric_employee_links`. No modifica `biometric_records`
(evidencia RAW). La coincidencia es textual exacta; sin normalizar ceros ni
sufijos. Documentos ambiguos (varios funcionarios) no generan vínculo.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.organization.employee import Employee
from app.modules.rrhh.models import Device, EmployeeLink, Record


@dataclass(frozen=True)
class LinkByDocumentResult:
    biometric_ids_found: int
    employees_found: int
    links_created: int
    links_already_existing: int
    unmatched: int
    unmatched_ids: tuple[str, ...] = ()

    def as_dict(self):
        return asdict(self)


def _unique_document_map(employees):
    """document_number -> employee.id solo cuando la CI es única."""
    candidates = defaultdict(list)
    for employee in employees:
        if employee.document_number:
            candidates[employee.document_number].append(employee.id)
    return {doc: ids[0] for doc, ids in candidates.items() if len(ids) == 1}


def link_employees_by_document(db: Session, *, device_id: str | None = None) -> LinkByDocumentResult:
    """Crea vínculos faltantes (device_id, user_id) → funcionario por CI.

    En marcaciones, `user_id` es la CI del reloj. No actualiza filas RAW.
    """
    pairs_query = select(Record.device_id, Record.user_id).distinct()
    if device_id:
        pairs_query = pairs_query.where(Record.device_id == device_id)
    pairs = list(db.execute(pairs_query.order_by(Record.device_id, Record.user_id)))

    biometric_ids = sorted({user_id for _, user_id in pairs if user_id})
    employees = list(db.scalars(select(Employee).where(Employee.document_number.is_not(None))))
    by_document = _unique_document_map(employees)

    created = 0
    already = 0
    unmatched_ids = []

    for device, user_id in pairs:
        if not user_id:
            continue
        if db.get(EmployeeLink, (device, user_id)) is not None:
            already += 1
            continue
        funcionario_id = by_document.get(user_id)
        if funcionario_id is None or db.get(Device, device) is None:
            unmatched_ids.append(user_id)
            continue
        db.add(EmployeeLink(device_id=device, user_id=user_id, funcionario_id=funcionario_id))
        created += 1

    db.flush()
    return LinkByDocumentResult(
        biometric_ids_found=len(biometric_ids),
        employees_found=len(employees),
        links_created=created,
        links_already_existing=already,
        unmatched=len(set(unmatched_ids)),
        unmatched_ids=tuple(sorted(set(unmatched_ids))),
    )
