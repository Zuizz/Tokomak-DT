"""Alignment request validation; no cross-machine numerical implementation."""
from dataclasses import dataclass
from typing import Any, Mapping
from ..data.schemas import Shot
from ..data.validation import DataValidationError
from .channel_policy import FORBIDDEN, approved_channels

class ScientificBlocker(DataValidationError):
    """A scientific prerequisite is absent; no substitute result is produced."""

@dataclass(frozen=True)
class AlignmentRequest:
    canonical_signals: tuple[str, ...]
    mode: str = 'reviewed_contract_only'

    def __post_init__(self) -> None:
        if (not self.canonical_signals or len(set(self.canonical_signals)) != len(self.canonical_signals)
                or set(self.canonical_signals) & FORBIDDEN or self.mode != 'reviewed_contract_only'):
            raise DataValidationError('Invalid alignment declaration; no implicit transformations')

def require_alignment_ready(shot: Shot, request: AlignmentRequest,
                            policy: Mapping[str, Any], audit: Mapping[str, Any]) -> None:
    """Reject unapproved inputs before any values can be aligned."""
    try:
        mapping = approved_channels(policy, audit, shot.reference.machine, shot.signals)
    except DataValidationError as error:
        raise ScientificBlocker(str(error)) from error
    if set(request.canonical_signals) - mapping.keys():
        raise ScientificBlocker('Requested signals are not approved')
    raise ScientificBlocker('Reviewed numerical alignment implementation and validation are unavailable')
