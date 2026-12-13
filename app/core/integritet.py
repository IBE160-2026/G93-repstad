"""Integritetskontroll av lagrede svar (AD-16). Én definisjon for `app/demo` og `eval/`.

Hashmetoden, som Epic 4 (`eval/lag_demofiler.py`) må bruke uendret:

- Algoritme: SHA-256, skrevet som 64 små heksadesimale tegn.
- `sha256_rasvar`: over `rasvar_tekst.encode("utf-8")`, der `rasvar_tekst` er
  strengverdien **etter** JSON-dekoding av demofilen (escape-sekvenser som `\\n` og
  `\\u00e5` er løst opp), ikke bytene i `T{n}.json`. Det er nøyaktig teksten porten
  returnerte i `Rasvar.rasvar_tekst`, uten trimming, normalisering eller endring av
  linjeskift. Teksten må kunne kodes som UTF-8 (ingen enslige surrogater). Hashen avhenger
  derfor ikke av hvordan JSON-fila er formatert eller escapet.
- `sha256_cv` og `sha256_annonse`: over bytene i `cv_fil` og `annonse_fil` slik de ligger
  i `data/testdata/`, lest som bytes uten dekoding eller normalisering. Filene er UTF-8
  uten BOM og uten `\\r` (AD-16), så bytene er de samme som UTF-8-bytene til teksten.
  Samme verdi gir `shasum -a 256 data/testdata/CV1.txt`.
- Demofilen selv er JSON i UTF-8 uten like nøkler og uten `NaN` eller `Infinity`
  (`app/demo/filer.py`); slike filer avvises før hashene kontrolleres.

En bestått kontroll betyr bare at råsvaret og filene ikke er endret mot de registrerte
referanseverdiene. Den er ikke alene bevis på at svaret kommer fra en ekte KI-kjøring;
opphavet kontrolleres mot evalueringsloggen i Epic 4.
"""

import hashlib
import hmac


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_tekst(tekst: str) -> str:
    """SHA-256 over UTF-8-bytene til `tekst`. Kaster `UnicodeEncodeError` ved enslige surrogater."""
    return sha256_hex(tekst.encode("utf-8", errors="strict"))


def lik_hash(forventet: str, data: bytes) -> bool:
    """Sammenligner med konstant tid; formen på `forventet` kontrolleres i modellen."""
    return hmac.compare_digest(forventet, sha256_hex(data))
