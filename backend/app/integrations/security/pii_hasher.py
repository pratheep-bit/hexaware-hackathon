import hmac
import hashlib
from typing import Optional

from app.config import settings

class PIIHasher:
    """
    India DPDP Act 2023 & GDPR Zero-Knowledge PII Anonymizer
    Converts sensitive VPAs, Phone Numbers, and Account Numbers into irreversible, salted cryptographic tokens.
    """

    def __init__(self, salt: Optional[str] = None):
        self.salt = salt or settings.DPDP_SALT

    def tokenize_vpa(self, vpa: str) -> str:
        """
        Tokenizes user@oksbi -> TOKEN_VPA_A1B2C3D4@oksbi (preserves bank routing suffix, anonymizes username).
        """
        if not vpa or "@" not in vpa:
            return self.tokenize_string(vpa or "anonymous")

        username, handle = vpa.split("@", 1)
        hashed_user = hmac.new(self.salt.encode("utf-8"), username.encode("utf-8"), hashlib.sha256).hexdigest()[:8].upper()
        return f"TOKEN_{hashed_user}@{handle}"

    def tokenize_string(self, text: str) -> str:
        """
        General SHA-256 pseudonymization.
        """
        hashed = hmac.new(self.salt.encode("utf-8"), text.encode("utf-8"), hashlib.sha256).hexdigest()[:12].upper()
        return f"TOKEN_{hashed}"

    def mask_name(self, name: str) -> str:
        """
        Masks personal names: "Rajesh Varma" -> "R****h V."
        """
        if not name:
            return "A****mous"
        parts = name.strip().split()
        if len(parts) == 1:
            n = parts[0]
            return n[0] + "****" + n[-1] if len(n) > 2 else n[0] + "*"
        
        first = parts[0]
        last = parts[-1]
        masked_first = first[0] + "****" + first[-1] if len(first) > 2 else first[0] + "*"
        return f"{masked_first} {last[0]}."

pii_hasher = PIIHasher()
