from pydantic import BaseModel, Field
from typing import Annotated, Literal

class Data(BaseModel):
    client_id: Annotated[str, Field(..., min_length=1, max_length=100, description='Unique client identifier')]
    network_packet_size: Annotated[int, Field(..., gt=0)]
    protocol_type: Annotated[Literal['TCP', 'UDP', 'ICMP'], Field(...)]
    login_attempts: Annotated[int, Field(..., ge=0)]
    session_duration: Annotated[float, Field(..., ge=0)]
    encryption_used: Annotated[Literal['AES', 'DES'], Field(...)]
    ip_reputation_score: Annotated[float, Field(..., ge=0, le=1)]
    failed_logins: Annotated[int, Field(..., ge=0)]
    browser_type: Annotated[Literal['Edge', 'Firefox', 'Chrome', 'Unknown', 'Safari'], Field(...)]
    unusual_time_access: Annotated[int, Field(..., description='1 for Yes, 0 for No')]

