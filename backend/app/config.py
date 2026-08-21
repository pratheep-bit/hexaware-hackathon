import os
from pydantic import BaseModel, model_validator

class Settings(BaseModel):
    PROJECT_NAME: str = "FraudGuard AI — Real-Time Payment Sentinel"
    VERSION: str = "2.4.0"
    API_V1_PREFIX: str = "/api/v1"
    PORT: int = int(os.getenv("PORT", "8088"))
    HOST: str = os.getenv("HOST", "0.0.0.0")
    ENV: str = os.getenv("ENV", "development").lower()
    
    # Latency & Risk SLA Thresholds
    SLA_LATENCY_BUDGET_MS: float = float(os.getenv("SLA_LATENCY_BUDGET_MS", "85.0"))
    RISK_THRESHOLD_ALLOW: float = float(os.getenv("RISK_THRESHOLD_ALLOW", "0.70"))
    RISK_THRESHOLD_BLOCK: float = float(os.getenv("RISK_THRESHOLD_BLOCK", "0.85"))
    
    # Mathematical Weights: Rules (35%) + Vector Similarity (45%) + Graph Proximity (20%)
    WEIGHT_RULES: float = 0.35
    WEIGHT_VECTOR: float = 0.45
    WEIGHT_GRAPH: float = 0.20

    # Cryptographic & Security Secrets (Sourced from Environment Variables)
    CBS_HMAC_SECRET: str = os.getenv("CBS_HMAC_SECRET", "")
    DPDP_SALT: str = os.getenv("DPDP_SALT", "")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./app.db")

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        """
        Validates cryptographic secret configuration.
        Fails loudly if any secret is unset or empty when ENV=production.
        In development/test environments, assigns safe ephemeral local defaults if unset.
        """
        required_secrets = {
            "CBS_HMAC_SECRET": self.CBS_HMAC_SECRET,
            "DPDP_SALT": self.DPDP_SALT,
            "JWT_SECRET": self.JWT_SECRET,
        }

        if self.ENV == "production":
            for secret_name, secret_val in required_secrets.items():
                if not secret_val or not secret_val.strip():
                    raise ValueError(
                        f"CRITICAL SECURITY CONFIGURATION ERROR: {secret_name} is empty or unset in production environment. "
                        f"Must be provided via environment variable."
                    )
        else:
            # Populate development-only fallback values if empty so local unit tests run without manual env setup
            if not self.CBS_HMAC_SECRET:
                self.CBS_HMAC_SECRET = "dev-insecure-cbs-secret"
            if not self.DPDP_SALT:
                self.DPDP_SALT = "dev-insecure-dpdp-salt"
            if not self.JWT_SECRET:
                self.JWT_SECRET = "dev-insecure-jwt-secret"

        return self

settings = Settings()

# Module-level exports for backwards compatibility
JWT_SECRET = settings.JWT_SECRET
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
