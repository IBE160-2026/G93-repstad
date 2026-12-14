# Konstruerte eksempler for evalueringsformatet (testfixtures)

Filene her er **konstruerte testfixtures**, skrevet for hånd til de automatiske testene i
Story 4.1. De er **ikke** fasit for T1–T6, ikke KI-svar, ikke vurderinger av KI-svar og
ikke resultater fra en evaluering. De skal aldri kopieres til `data/fasit/`, brukes som mal
for den ekte fasiten eller presenteres som evalueringsresultater.

- `konstruert-cv.txt` og `konstruert-annonse.txt`: egne, fiktive tekster. De er ikke hentet
  fra `data/testdata/` og har ingenting med CV1–CV5 eller A1–A6 å gjøre.
- `konstruert-fasit.json`: en minifasit i formatet `f1`. Feltet `testkombinasjon` må ha en
  verdi fra T1–T6 for at formatet skal godta fila; verdien `T1` er bare en plassholder.
  Testene kopierer fila til `tmp_path/T1.json`, fordi `les_fasit` krever at filnavnet
  stemmer med `testkombinasjon`.
- `konstruert-skjema.json`: et miniskjema i formatet `s1` med `evaluering_id`
  `konstruert-eksempel`, en `rasvar_sha256` som bare består av nuller, og `fasit_sha256`
  lik SHA-256 av `konstruert-fasit.json`. Endres fasitfila, må hashen oppdateres (det
  kontrolleres av `test_konstruert_skjema_viser_til_den_konstruerte_fasiten`).

Hver begrunnelse begynner med «KONSTRUERT», og tekstfilene begynner med
«KONSTRUERT TESTFIXTURE – ikke en del av T1–T6.».
