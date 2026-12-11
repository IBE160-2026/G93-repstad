// Seksjon 2: kravanalysen, minimal visning (Story 1.4). Hvert krav viser kravtekst,
// status og enten det bekreftede sitatet eller den faste advarselen for en ubekreftet
// kildehenvisning (FR-6, UX-DR13). En ubekreftet kildehenvisning er `null` i tilstanden,
// så den kan ikke vises her. Kildekontrollen gjelder bare `kildehenvisning`: den sier
// ingenting om forslag eller søknadsutkast.
// Tabeller, statusmerker og statusforklaring kommer i Story 1.5.
// Tekst settes alltid med `textContent` (AD-18).

import { TEKSTER } from "../tekster.js";

function del(klasse, tekst) {
  const element = document.createElement("span");
  element.className = klasse;
  element.textContent = tekst;
  return element;
}

function tegnKrav(krav) {
  const punkt = document.createElement("li");
  punkt.className = "krav";
  punkt.append(
    del("krav-tekst", krav.tekst),
    " ",
    del("krav-status", TEKSTER.status[krav.status] ?? ""),
  );
  if (krav.kildehenvisning_ubekreftet) {
    punkt.append(" ", del("krav-advarsel", TEKSTER.ubekreftetKilde));
  } else if (krav.status === "dekket" && krav.kildehenvisning !== null) {
    punkt.append(" ", del("krav-sitat", krav.kildehenvisning));
  }
  return punkt;
}

export function tegnKravanalyse(tilstand, seksjon, liste) {
  if (tilstand.analyse === null) {
    seksjon.hidden = true;
    liste.replaceChildren();
    return;
  }
  liste.replaceChildren(...tilstand.analyse.krav.map(tegnKrav));
  seksjon.hidden = false;
}
