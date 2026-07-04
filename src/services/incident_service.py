import uuid
from src.models import Incident

def generate_tracking_id() -> str:
    """Generates a unique, human-readable prefix-based tracking ID."""
    return f"CS-{uuid.uuid4().hex[:8].upper()}"

def calculate_priority(loss_amount: float) -> str:
    """Business rule: Priority escalates if loss exceeds 10,000."""
    return "High" if loss_amount > 10000 else "Normal"

def prepare_incident(data, user_id: int) -> Incident:
    """Factory function to build an incident instance with business logic applied."""
    return Incident(
        tracking_id=generate_tracking_id(),
        title=data.title,
        description=data.description,
        category=data.category,
        loss_amount=data.loss_amount,
        priority=calculate_priority(data.loss_amount),
        reporter_id=user_id
    )