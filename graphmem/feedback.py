"""SQLite-backed human feedback store."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlmodel import Field, Session, SQLModel, create_engine, select


class CorrectionRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    session_id: str = Field(index=True)
    turn_id: int = Field(index=True)
    context_id: str = Field(default="default", index=True)

    original_claim: str
    corrected_claim: str
    correction_type: str = Field(index=True)  # factual_error | misextracted | outdated
    source: str = Field(default="user")  # user | reviewer | system
    notes: Optional[str] = None


class FeedbackStore:
    """Persists correction signals for extraction quality improvements."""

    def __init__(self, db_path: str = ".graphmem/feedback.db") -> None:
        path = Path(db_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{path}", echo=False)
        SQLModel.metadata.create_all(self.engine)

    def record_correction(
        self,
        *,
        original_claim: str,
        corrected_claim: str,
        correction_type: str,
        session_id: str = "default",
        turn_id: int = 0,
        context_id: str = "default",
        source: str = "user",
        notes: str | None = None,
    ) -> CorrectionRecord:
        record = CorrectionRecord(
            original_claim=original_claim.strip(),
            corrected_claim=corrected_claim.strip(),
            correction_type=correction_type.strip(),
            session_id=session_id,
            turn_id=turn_id,
            context_id=context_id,
            source=source,
            notes=notes,
        )
        with Session(self.engine) as session:
            session.add(record)
            session.commit()
            session.refresh(record)
        return record

    def list_corrections(self, *, session_id: str | None = None) -> list[CorrectionRecord]:
        with Session(self.engine) as session:
            query = select(CorrectionRecord).order_by(CorrectionRecord.created_at.desc())
            if session_id:
                query = query.where(CorrectionRecord.session_id == session_id)
            return list(session.exec(query))

    def count(self) -> int:
        with Session(self.engine) as session:
            return len(list(session.exec(select(CorrectionRecord.id))))
