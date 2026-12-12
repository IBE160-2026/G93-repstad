// Varselboksen i seksjon 1 (UX-tilstand E1/E2, UX-DR20). Tegnes fra tilstanden.
// Meldingene kommer bare fra `tekster.js` og settes med `textContent` (AD-18); boksen
// inneholder aldri brukertekst. Lengdefeil (S0a) vises ved feltene, ikke her.
// E2 (`ugyldig_nokkel`) er midlertidig: bare «Lukk», ingen modusbytte (Story 3.6).

import { kanAnalysere } from "../state.js";
import { TEKSTER } from "../tekster.js";

const LENGDEFEIL = new Set(["for_kort", "for_lang"]);

// Feiltypen boksen skal vise, eller `null`. Ukjente typer gir `intern_feil`. Det gjelder
// foreløpig også `lagret_svar_*` og `ikke_tilgjengelig_i_demo`, som ikke kan komme i
// vanlig modus; Story 3.x må gi dem egne tekster og bare «Lukk».
export function varselType(tilstand) {
  if (tilstand.feil === null || tilstand.feil.omrade !== "seksjon1") {
    return null;
  }
  const annen = tilstand.feil.feil.find((f) => !LENGDEFEIL.has(f.type));
  if (annen === undefined) {
    return null;
  }
  if (annen.type === "ugyldig_nokkel") {
    return "ugyldig_nokkel";
  }
  return Object.hasOwn(TEKSTER.analysefeil, annen.type) ? annen.type : "intern_feil";
}

export function tegnVarsel(tilstand, el) {
  const type = varselType(tilstand);
  if (type === null) {
    el.boks.hidden = true;
    return;
  }
  const e2 = type === "ugyldig_nokkel";
  const [fet, resten] = e2 ? TEKSTER.ugyldigNokkel : TEKSTER.analysefeil[type];
  const sterk = document.createElement("strong");
  sterk.textContent = fet;
  const tekst = e2 ? ` ${resten}` : ` ${resten} ${TEKSTER.analyseBeholdt}`;
  el.melding.replaceChildren(sterk, document.createTextNode(tekst));
  el.provIgjen.hidden = e2;
  // «Prøv igjen» følger de samme reglene som «Analyser» (bekreftelse, én handling).
  el.provIgjen.disabled = !kanAnalysere(tilstand);
  el.boks.dataset.type = type;
  el.boks.hidden = false;
}
