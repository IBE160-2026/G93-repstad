"""Inputkontroll (AD-14).

Story 1.1 innfører bare grensekonstantene. Selve lengdekontrollen kommer i Story 1.3.
Grensene er foreløpige (PRD FR-2, FR-3) og leveres til frontend via `GET /api/status`.
"""

CV_MIN = 300
ANNONSE_MIN = 200
MAKS = 15_000
