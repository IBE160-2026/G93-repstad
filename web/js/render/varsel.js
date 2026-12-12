// Varselboksene i seksjon 1 (analyse) og seksjon 4 (nytt søknadsutkast), UX-tilstand
// E1/E2 og UX-DR20. Tegnes fra tilstanden. Meldingene kommer bare fra `tekster.js` og
// settes med `textContent` (AD-18); boksen inneholder aldri brukertekst. Lengdefeil
// (S0a) i seksjon 1 vises ved feltene, ikke her.
// E2 (`ugyldig_nokkel`) er midlertidig: bare «Lukk», ingen modusbytte (Story 3.6).

import { kanAnalysere, kanGenerere } from "../state.js";
import { TEKSTER } from "../tekster.js";

const LENGDEFEIL = new Set(["for_kort", "for_lang"]);
// Den eksisterende hjelpeteksten om bekreftelse (seksjon 1), PF-14.
export const HJELP_ID = "analyser-hjelp";

// Feiltypen boksen i `omrade` skal vise, eller `null`. Ukjente typer gir `intern_feil`.
// Det gjelder foreløpig også `lagret_svar_*` og `ikke_tilgjengelig_i_demo`, som ikke kan
// komme i vanlig modus; Story 3.x må gi dem egne tekster og bare «Lukk».
// I seksjon 4 er grunnlaget allerede kontrollert, så også lengdefeil (for eksempel
// kravgrensene med `felt: null`) og 400 vises som `intern_feil` (Story 2.5, punkt 6).
export function varselType(tilstand, omrade = "seksjon1") {
  if (tilstand.feil === null || tilstand.feil.omrade !== omrade) {
    return null;
  }
  const annen =
    omrade === "seksjon1"
      ? tilstand.feil.feil.find((f) => !LENGDEFEIL.has(f.type))
      : tilstand.feil.feil[0];
  if (annen === undefined) {
    return null;
  }
  if (annen.type === "ugyldig_nokkel") {
    return "ugyldig_nokkel";
  }
  return Object.hasOwn(TEKSTER.analysefeil, annen.type) ? annen.type : "intern_feil";
}

// Første (fete) setning og resten, etter område og type (EXPERIENCE.md).
function meldingstekst(type, omrade) {
  if (type === "ugyldig_nokkel") {
    return TEKSTER.ugyldigNokkel;
  }
  const [forste, andre] = TEKSTER.analysefeil[type];
  if (omrade === "seksjon4") {
    return [TEKSTER.utkastIkkeLaget, `${TEKSTER.utkastBeholdt} ${andre}`];
  }
  return [forste, `${andre} ${TEKSTER.analyseBeholdt}`];
}

// En deaktivert KI-knapp viser til hjelpeteksten om bekreftelse mens den mangler
// (PF-14), og ellers ikke, så skjermlesere ikke leser den unødig.
export function settBekreftelseshjelp(knapp, tilstand) {
  const mangler =
    tilstand.modus === "vanlig" && tilstand.bekreftet !== true && tilstand.pagaende === null;
  if (mangler) {
    knapp.setAttribute("aria-describedby", HJELP_ID);
  } else {
    knapp.removeAttribute("aria-describedby");
  }
}

export function tegnVarsel(tilstand, el, omrade = "seksjon1") {
  const type = varselType(tilstand, omrade);
  if (type === null) {
    el.boks.hidden = true;
    return;
  }
  const e2 = type === "ugyldig_nokkel";
  const [fet, resten] = meldingstekst(type, omrade);
  const sterk = document.createElement("strong");
  sterk.textContent = fet;
  el.melding.replaceChildren(sterk, document.createTextNode(` ${resten}`));
  el.provIgjen.hidden = e2;
  // «Prøv igjen» følger de samme reglene som handlingen den gjentar (bekreftelse,
  // én handling om gangen).
  if (omrade === "seksjon4") {
    el.provIgjen.disabled = !kanGenerere(tilstand);
    settBekreftelseshjelp(el.provIgjen, tilstand);
    // E1 i seksjon 4 har bare «Prøv igjen» (EXPERIENCE.md); E2 har «Lukk».
    el.lukk.hidden = !e2;
  } else {
    el.provIgjen.disabled = !kanAnalysere(tilstand);
  }
  el.boks.dataset.type = type;
  el.boks.hidden = false;
}
