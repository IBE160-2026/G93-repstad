// Tegner seksjon 1 fra tilstanden: tegnteller, feltfeil (S0a), personvernboks,
// hjelpetekst og «Analyser» (UX-DR5–8). Tekst settes bare med `textContent`.

import { kanAnalysere, statusmelding } from "../state.js";
import { lengde } from "../tegn.js";
import { TEKSTER } from "../tekster.js";

// Bare gyldige lengdefeil vises som feltfeil. `api.js` avviser ugyldige feillister;
// dette er en ekstra vakt mot NaN og feil felt (R7).
function erLengdefeil(feil) {
  return (
    (feil.type === "for_kort" || feil.type === "for_lang") &&
    Number.isInteger(feil.grense) &&
    Number.isInteger(feil.lengde)
  );
}

function feltfeil(tilstand, felt) {
  if (tilstand.feil === null || tilstand.feil.omrade !== "seksjon1") {
    return null;
  }
  return tilstand.feil.feil.find((feil) => feil.felt === felt && erLengdefeil(feil)) ?? null;
}

function feilmelding(feil) {
  if (feil.type === "for_kort") {
    return TEKSTER.forKort(feil.felt, feil.grense, feil.lengde);
  }
  return TEKSTER.forLang(feil.felt, feil.grense, feil.lengde);
}

function tegnFelt(tilstand, felt, el) {
  const maks = tilstand.grenser?.maks ?? null;
  const antall = lengde(tilstand.felter[felt]);
  el.teller.textContent = maks === null ? "" : TEKSTER.teller(antall, maks);
  el.teller.classList.toggle("over", maks !== null && antall > maks);

  const feil = feltfeil(tilstand, felt);
  el.felt.readOnly = tilstand.pagaende !== null;
  el.felt.classList.toggle("feil", feil !== null);
  if (feil === null) {
    el.felt.removeAttribute("aria-invalid");
    el.feil.textContent = "";
    el.feil.hidden = true;
  } else {
    el.felt.setAttribute("aria-invalid", "true");
    el.feil.textContent = feilmelding(feil);
    el.feil.hidden = false;
  }
}

export function forsteFeltMedFeil(tilstand) {
  for (const felt of ["cv", "annonse"]) {
    if (feltfeil(tilstand, felt) !== null) {
      return felt;
    }
  }
  return null;
}

// Meldingene for analysen. «Nytt søknadsutkast er laget.» og lasteteksten for nytt
// utkast vises i statuslinjen i seksjon 4 (A1, `render/utkast.js`), ikke her, så
// ingen melding leses opp to ganger.
const MELDINGER = { ferdig: "analyseFerdig", oppdatert: "analyseOppdatert" };

// Statuslinjen (UX-DR9): lasteteksten mens analysen pågår (S1), ellers meldingen som
// `statusmelding` avleder av tilstanden.
export function tegnSeksjon1(tilstand, el) {
  tegnFelt(tilstand, "cv", el.cv);
  tegnFelt(tilstand, "annonse", el.annonse);

  const vanlig = tilstand.modus === "vanlig";
  el.personvern.hidden = !vanlig;
  el.bekreftet.checked = tilstand.bekreftet;

  const analyserer = tilstand.pagaende === "analyse";
  el.spinner.hidden = !analyserer;
  const melding = statusmelding(tilstand);
  el.statuslinje.textContent = analyserer
    ? TEKSTER.lasterAnalyse
    : Object.hasOwn(MELDINGER, melding ?? "")
      ? TEKSTER[MELDINGER[melding]]
      : "";

  const kan = kanAnalysere(tilstand);
  el.analyser.disabled = !kan;
  if (analyserer) {
    el.analyser.textContent = TEKSTER.analyserer;
  } else {
    el.analyser.textContent =
      tilstand.analyse === null ? TEKSTER.analyser : TEKSTER.analyserPaaNytt;
  }
  // Hjelpeteksten forklarer hvorfor knappen er deaktivert, men ikke under et kall.
  // Den knyttes til knappen bare mens den vises, så skjermlesere ikke leser den ellers (R6).
  const visHjelp = !kan && vanlig && tilstand.pagaende === null;
  el.hjelp.hidden = !visHjelp;
  if (visHjelp) {
    el.analyser.setAttribute("aria-describedby", el.hjelp.id);
  } else {
    el.analyser.removeAttribute("aria-describedby");
  }
}
