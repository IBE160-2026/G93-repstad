"""Feiltyper og HTTP-status (AD-10).

`KIFeil` er den eneste unntaksklassen for feiltypene i AD-10. Porten kaster den
(AD-3), og pipeline kaster den for `ufullstendig_svar` (AD-4). Unntaksteksten er
bare feiltypen, slik at brukertekst eller råsvar aldri følger med (AD-12).
`server_utilgjengelig` finnes bare i frontend og er derfor ikke med her.
"""

from typing import Literal, get_args

Feltnavn = Literal["cv", "annonse"]

Feiltype = Literal[
    "for_kort",
    "for_lang",
    "ugyldig_foresporsel",
    "ikke_tilgjengelig_i_demo",
    "ugyldig_nokkel",
    "kvote",
    "tidsavbrudd",
    "nettverksfeil",
    "tjenestefeil",
    "ufullstendig_svar",
    "intern_feil",
    "lagret_svar_mangler",
    "lagret_svar_ugyldig",
]

HTTP_STATUS: dict[str, int] = {
    "for_kort": 422,
    "for_lang": 422,
    "ugyldig_foresporsel": 400,
    "ikke_tilgjengelig_i_demo": 409,
    "ugyldig_nokkel": 502,
    "kvote": 502,
    "tidsavbrudd": 504,
    "nettverksfeil": 502,
    "tjenestefeil": 502,
    "ufullstendig_svar": 502,
    "intern_feil": 500,
    "lagret_svar_mangler": 404,
    "lagret_svar_ugyldig": 500,
}


class KIFeil(Exception):
    """Feil med en fast type fra AD-10. Inneholder aldri brukertekst."""

    def __init__(
        self,
        type: Feiltype,
        felt: Feltnavn | None = None,
        grense: int | None = None,
        lengde: int | None = None,
    ) -> None:
        if type not in HTTP_STATUS:
            raise ValueError(f"ukjent feiltype: {type!r}")
        if felt not in (None, *get_args(Feltnavn)):
            raise ValueError(f"ukjent felt: {felt!r}")
        super().__init__(type)
        self.type = type
        self.felt = felt
        self.grense = grense
        self.lengde = lengde
