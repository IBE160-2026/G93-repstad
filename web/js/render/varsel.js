// Varselboksene i seksjon 1 (analyse) og seksjon 4 (nytt søknadsutkast), UX-tilstand
// E1/E2 og UX-DR20. Tegnes fra tilstanden. Meldingene kommer bare fra `tekster.js` og
// settes med `textContent` (AD-18); boksen inneholder aldri brukertekst. Lengdefeil
// (S0a) i seksjon 1 vises ved feltene, ikke her.
// E2 (`ugyldig_nokkel`) har «Gå til demomodus» og «Lukk» i begge boksene (Story 3.6, FR-18).
// Modusen byttes bare når brukeren trykker knappen, aldri av seg selv.

import { kanAnalysere, kanGenerere, viserUgyldigNokkel } from "../state.js";
import { TEKSTER } from "../tekster.js";

const LENGDEFEIL = new Set(["for_kort", "for_lang"]);
// Den eksisterende hjelpeteksten om bekreftelse (seksjon 1), PF-14.
export const HJELP_ID = "analyser-hjelp";

// Feiltypen boksen i `omrade` skal vise, eller `null`. Ukjente typer gir `intern_feil`.
// I vanlig modus gjelder det også `lagret_svar_*` og `ikke_tilgjengelig_i_demo`; i demomodus
// har `lagret_svar_*` egne tekster (område `demo`, Story 3.5).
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
  // Lagret svar (Story 3.5, beslutningspunkt 3): de to demofeilene fra EXPERIENCE.md, ellers
  // som demolisten under.
  if (omrade === "demo" && ["lagret_svar_mangler", "lagret_svar_ugyldig"].includes(annen.type)) {
    return annen.type;
  }
  // Demolisten (Story 3.3): «ingen kontakt med appen», også ved tidsavbrudd (P3; teksten
  // for tidsavbrudd handler om AI-tjenesten), ellers feil i appen.
  if (omrade === "demoliste" || omrade === "demo") {
    return ["server_utilgjengelig", "tidsavbrudd"].includes(annen.type)
      ? "server_utilgjengelig"
      : "intern_feil";
  }
  if (annen.type === "ugyldig_nokkel") {
    return "ugyldig_nokkel";
  }
  return Object.hasOwn(TEKSTER.analysefeil, annen.type) ? annen.type : "intern_feil";
}

// Første (fete) setning og resten, etter område og type (EXPERIENCE.md).
// Demolisten (Story 3.3, beslutningspunkt 5): EXPERIENCE.md har ingen egen melding når
// listen ikke kan hentes. Bare den andre setningen for feiltypen brukes, fordi den første
// («Analysen ble ikke fullført.») ikke gjelder her. Ingen fet setning.
// Demofeil (Story 3.5): tekstene fra «Feilmeldinger i demomodus» med id-en meldingen gjelder,
// ellers som demolisten.
function meldingstekst(type, omrade, tilstand) {
  if (type === "lagret_svar_mangler") {
    return TEKSTER.ingenLagretSvar(tilstand.feil.id);
  }
  if (type === "lagret_svar_ugyldig") {
    return TEKSTER.lagretUgyldig(tilstand.feil.id);
  }
  if (omrade === "demoliste" || omrade === "demo") {
    return [null, TEKSTER.analysefeil[type][1]];
  }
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
  const [fet, resten] = meldingstekst(type, omrade, tilstand);
  if (fet === null) {
    el.melding.replaceChildren(document.createTextNode(resten));
  } else {
    const sterk = document.createElement("strong");
    sterk.textContent = fet;
    el.melding.replaceChildren(sterk, document.createTextNode(` ${resten}`));
  }
  // Demofeil har aldri «Prøv igjen», fordi ingenting sendes til AI-tjenesten (EXPERIENCE.md):
  // demolisten har bare «Lukk», og et lagret svar har «Lukk» unntatt ved «mangler» (ingen knapp).
  el.provIgjen.hidden = e2 || omrade === "demoliste" || omrade === "demo";
  // «Gå til demomodus» bare ved E2 (beslutningspunkt 6), etter samme regel som byttet i
  // `state.js`, så en synlig knapp alltid virker og en skjult aldri gjør det (P1, steg 4).
  el.gaaTilDemo.hidden = !(e2 && viserUgyldigNokkel(tilstand));
  // «Prøv igjen» følger de samme reglene som handlingen den gjentar (bekreftelse,
  // én handling om gangen).
  if (omrade === "demoliste") {
    el.lukk.hidden = false;
  } else if (omrade === "demo") {
    // «Ingen gyldig lagret svar» har ingen knapp i EXPERIENCE.md; de andre har «Lukk».
    el.lukk.hidden = type === "lagret_svar_mangler";
  } else if (omrade === "seksjon4") {
    el.provIgjen.disabled = !kanGenerere(tilstand);
    settBekreftelseshjelp(el.provIgjen, tilstand);
    // E1 i seksjon 4 har bare «Prøv igjen» (EXPERIENCE.md); E2 har «Lukk».
    el.lukk.hidden = !e2;
  } else {
    el.provIgjen.disabled = !kanAnalysere(tilstand);
    // Boksen deles med demofeilene, der «Lukk» kan være skjult (Story 3.5).
    el.lukk.hidden = false;
  }
  el.boks.dataset.type = type;
  el.boks.hidden = false;
}
