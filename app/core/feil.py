"""Feiltyper og HTTP-status (AD-10).

`KIFeil` er unntaksklassen for én feil fra AD-10, og `Inputfeil` samler lengdefeil
(AD-14) som kan gjelde begge felt samtidig. Porten kaster `KIFeil`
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


class Inputfeil(Exception):
    """Én eller to lengdefeil fra inputkontrollen (AD-14), sendt som ett 422-svar.

    AD-10 tillater flere feilelementer bare ved lengdefeil. `KIFeil` har ett element,
    så lengdefeilene samles her. Arver direkte fra `Exception`, uten eget hierarki.
    Unntaksteksten er bare typene, aldri brukertekst (AD-12).
    """

    def __init__(self, feil: list[KIFeil]) -> None:
        # AD-10: høyst to elementer, ett per felt, CV-teksten først, med heltall.
        if [f.felt for f in feil] not in (["cv"], ["annonse"], ["cv", "annonse"]):
            raise ValueError("Inputfeil krever én lengdefeil per felt, CV-teksten først")
        for f in feil:
            if f.type not in ("for_kort", "for_lang"):
                raise ValueError("Inputfeil godtar bare lengdefeil")
            for verdi in (f.grense, f.lengde):
                if type(verdi) is not int or verdi < 0:
                    raise ValueError("grense og lengde må være heltall ≥ 0")
        super().__init__(",".join(f.type for f in feil))
        self.feil = tuple(feil)
