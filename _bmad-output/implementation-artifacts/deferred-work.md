# Utsatt arbeid

Funn fra kodegjennomganger som ikke hører til storyen der de ble funnet.

- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Appen forutsetter redigerbar installasjon (`uv sync`); ved `pip install .` eller `uv tool install` peker `PROSJEKTROT` inn i site-packages, og `web/` og `.env` finnes ikke.
  evidence: `PROSJEKTROT = Path(__file__).resolve().parent.parent` i `app/konfig.py`, og `web/` er ikke med i hjulet fra `uv_build`; må dokumenteres eller sikres med tydelig feilmelding senest i Epic 5.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Tester merket `browser` er unntatt nettverksvakten og har ennå ingen egen nettverkssperre.
  evidence: `nettverksvakt` i `tests/conftest.py` returnerer tidlig for markøren `browser`; må løses (f.eks. Playwright route-blokkering utenfor loopback) når nettlesertestene innføres.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Story-nøklene i `sprint-status.yaml` har æøå/é, er avkortet til 60 tegn, og datoene står som `MM-DD-ÅÅÅÅ`.
  evidence: Laget av BMAD-skriptet `sprint_plan.py` (som ikke skal endres); stemmer ikke med ASCII-konvensjonen i epic-konteksten eller med spec-filnavnet.
- source_spec: `_bmad-output/implementation-artifacts/spec-1-1-teknisk-spike-og-prosjektskjelett.md`
  summary: Unntaket for `DeprecationWarning` fra `opentelemetry._logs` i `pyproject.toml` må fjernes når FastAPI eller OpenTelemetry har rettet importen.
  evidence: FastAPI 0.165.0 importerer det utdaterte `opentelemetry._logs` (opentelemetry-api 1.46.1); unntaket er midlertidig og har ellers ingen oppfølging.
