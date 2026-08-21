import logging
from typing import Optional
from fastapi import Request, HTTPException, status

logger = logging.getLogger(__name__)

class MTLSValidationMiddleware:
    """
    Mutual TLS (mTLS) & Client Certificate Verification Middleware
    Validates X.509 client certificate headers provided by edge reverse proxies (Envoy / Kong / NGINX).
    """

    def __init__(self, required: bool = False, trusted_issuers: Optional[list] = None):
        self.required = required
        self.trusted_issuers = trusted_issuers or ["CN=Hexaware Root CA", "CN=RBI Financial Gateway CA"]

    async def verify_client_cert(self, request: Request) -> bool:
        # Check standard reverse-proxy certificate headers
        client_cert_verified = request.headers.get("X-SSL-Client-Verify", "NONE")
        client_cert_issuer = request.headers.get("X-SSL-Client-I-DN", "")
        client_cert_subject = request.headers.get("X-SSL-Client-S-DN", "")

        if not self.required:
            return True

        if client_cert_verified != "SUCCESS":
            logger.warning(f"mTLS verification failed: Status={client_cert_verified}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="mTLS Client Certificate Verification Failed: Missing or untrusted certificate"
            )

        logger.info(f"mTLS Client Verified: Subject='{client_cert_subject}' Issuer='{client_cert_issuer}'")
        return True

mtls_validator = MTLSValidationMiddleware()
