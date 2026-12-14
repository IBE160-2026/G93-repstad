# Konstruerte demofiler (testfixtures)

Filene her er **konstruerte testfixtures**, skrevet for hånd til de automatiske testene i
Story 3.4 og 3.5. De er **ikke** KI-genererte svar, ikke resultater fra en evaluering og
ikke lagrede svar som appen viser til brukere. De skal aldri kopieres til
`data/lagrede-svar/` eller presenteres som evalueringssvar.

Merkingen står også i selve fila: `evaluering_id`, `modell`, `sdk_versjon` og `request_id`
sier «testfixture», og søknadsutkastet begynner med «KONSTRUERT TESTFIXTURE, IKKE ET
KI-SVAR.».

- `T1.json`: gyldig `Demofil` for T1 (CV1 og A1). Kravet K6 er bevisst merket som dekket
  med et sitat som ikke står i CV1, så kildekontrollen skal nedgradere det (FR-6, AD-8).

## Hashene

Hashene følger metoden i `app/core/integritet.py`. For `T1.json` ble de beregnet med
`shasum -a 256`, som gir samme verdi:

- `sha256_cv` og `sha256_annonse`: over bytene i fila slik den ligger, for eksempel
  `shasum -a 256 data/testdata/CV1.txt data/testdata/A1.txt`.
- `sha256_rasvar`: over UTF-8-bytene til **strengverdien** `rasvar_tekst` etter
  JSON-dekoding, ikke over bytene i `T1.json`. Skriv verdien til en fil uten ekstra
  linjeskift på slutten og kjør `shasum -a 256` på den.

`tests/unit/test_innlaster.py` beregner alle tre på nytt og feiler hvis de ikke stemmer.
Endres CV1, A1 eller råsvaret, må hashene beregnes på nytt på samme måte.

Ekte demofiler ligger i `data/lagrede-svar/` og lages av `eval/lag_demofiler.py` fra evalueringsloggen
(Story 4.6, AD-16). De er faktiske KI-svar fra den formelle evalueringen E1, ikke disse fixturene.
