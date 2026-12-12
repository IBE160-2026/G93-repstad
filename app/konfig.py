"""Konfigurasjon. Eneste sted i appen som leser miljøvariabler og `.env` (AD-3).

Uten nøkkel, med tom nøkkel eller med en nøkkel som bare består av mellomrom
starter appen i demomodus (AD-5, FR-12). Mellomrom og linjeskift foran og bak
nøkkelen fjernes. Om nøkkelen er gyldig, oppdages først ved et kall til
KI-tjenesten (FR-18).

Prioritet: en miljøvariabel går foran `.env`, også når den er satt, men tom.
`ANTHROPIC_API_KEY=` i miljøet gir derfor demomodus selv om `.env` har en nøkkel.
`.env` leses som UTF-8, med eller uten BOM.
"""

from pathlib import Path

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.kontrakt import Modus

PROSJEKTROT = Path(__file__).resolve().parent.parent
ENV_FIL = PROSJEKTROT / ".env"


class Konfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FIL, env_file_encoding="utf-8-sig", extra="ignore"
    )

    anthropic_api_key: SecretStr | None = None
    # Leses bare for å avvise den (Story 1.8): SDK-en bruker variabelen, og den kan
    # overstyre autorisasjonen. SecretStr, så verdien aldri vises i repr eller logger.
    anthropic_custom_headers: SecretStr | None = None

    @field_validator("anthropic_api_key", mode="before")
    @classmethod
    def _rens_nokkel(cls, verdi):
        if isinstance(verdi, str):
            return verdi.strip() or None
        return verdi

    @property
    def modus(self) -> Modus:
        return "demo" if self.anthropic_api_key is None else "vanlig"
