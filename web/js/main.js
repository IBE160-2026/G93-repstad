// Kobler sammen siden: tekster, hendelser, API og tegning fra tilstanden.

import { analyser, hentStatus } from "./api.js";
import { tegnKravanalyse } from "./render/kravanalyse.js";
import { forsteFeltMedFeil, tegnSeksjon1 } from "./render/seksjon1.js";
import {
  abonner,
  analyseFeilet,
  analyseFullfort,
  hentTilstand,
  settBekreftet,
  settFelt,
  settStatus,
  startAnalyse,
} from "./state.js";
import { TEKSTER } from "./tekster.js";

const hent = (id) => document.getElementById(id);

const el = {
  appnavn: hent("appnavn"),
  topptekst: hent("topptekst"),
  seksjon1: hent("seksjon1-tittel"),
  cvEtikett: hent("cv-etikett"),
  annonseEtikett: hent("annonse-etikett"),
  cv: { felt: hent("cv"), teller: hent("cv-teller"), feil: hent("cv-feil") },
  annonse: { felt: hent("annonse"), teller: hent("annonse-teller"), feil: hent("annonse-feil") },
  personvern: hent("personvern"),
  personvernTittel: hent("personvern-tittel"),
  personvernTekst: hent("personvern-tekst"),
  bekreftet: hent("bekreftet"),
  bekreftelse: hent("bekreftelse-etikett"),
  hjelp: hent("analyser-hjelp"),
  analyser: hent("analyser"),
  spinner: hent("spinner"),
  statuslinje: hent("statuslinje"),
  kravanalyse: hent("kravanalyse-tittel"),
  kravanalyseOverskrift: hent("kravanalyse-overskrift"),
  seksjon2: { seksjon: hent("seksjon2"), forklaring: hent("statusforklaring"), grupper: hent("kravgrupper") },
};

function settTekster() {
  el.appnavn.textContent = TEKSTER.appnavn;
  el.topptekst.textContent = TEKSTER.topptekst;
  el.seksjon1.textContent = TEKSTER.seksjon1;
  el.cvEtikett.textContent = TEKSTER.cvEtikett;
  el.annonseEtikett.textContent = TEKSTER.annonseEtikett;
  el.cv.felt.placeholder = TEKSTER.cvPlassholder;
  el.annonse.felt.placeholder = TEKSTER.annonsePlassholder;
  el.personvernTittel.textContent = TEKSTER.personvernTittel;
  el.personvernTekst.textContent = TEKSTER.personvernTekst;
  el.bekreftelse.textContent = TEKSTER.bekreftelse;
  el.hjelp.textContent = TEKSTER.analyserHjelp;
  el.analyser.textContent = TEKSTER.analyser;
  el.kravanalyse.textContent = TEKSTER.kravanalyse;
}

function tegn(tilstand) {
  tegnSeksjon1(tilstand, el);
  tegnKravanalyse(tilstand, el.seksjon2);
}

// Fokus til det første feltet med feil (S0a), etter kontroll i nettleseren eller 422.
// Gir `true` når fokus ble flyttet.
function fokuserFeltfeil() {
  const felt = forsteFeltMedFeil(hentTilstand());
  if (felt !== null) {
    el[felt].felt.focus();
    return true;
  }
  return false;
}

// Knappen deaktiveres under kallet og mister da fokus til `body`. Fokus gis tilbake
// bare da, så et element brukeren selv har flyttet til, beholder det (UX-DR30, R1).
function gjenopprettFokus(hadde) {
  if (document.activeElement === document.body && hadde instanceof HTMLElement) {
    hadde.focus({ preventScroll: true });
  }
}

async function kjorAnalyse() {
  const forste = hentTilstand().analyse === null;
  const hadde = document.activeElement;
  const foresporsel = startAnalyse();
  if (foresporsel === null) {
    fokuserFeltfeil();
    return;
  }
  const svar = await analyser(foresporsel);
  if (svar.ok) {
    analyseFullfort(svar.data, foresporsel);
    if (forste) {
      // UX-DR30: bare etter første analyse rulles det og fokus flyttes.
      el.kravanalyseOverskrift.scrollIntoView({ block: "start" });
      el.kravanalyseOverskrift.focus({ preventScroll: true });
    } else {
      gjenopprettFokus(hadde);
    }
  } else {
    analyseFeilet(svar.feil);
    // Feltfeil (422) har forrang; ellers gis fokus tilbake.
    if (!fokuserFeltfeil()) {
      gjenopprettFokus(hadde);
    }
  }
}

async function start() {
  settTekster();
  abonner(tegn);
  el.cv.felt.addEventListener("input", () => settFelt("cv", el.cv.felt.value));
  el.annonse.felt.addEventListener("input", () => settFelt("annonse", el.annonse.felt.value));
  el.bekreftet.addEventListener("change", () => settBekreftet(el.bekreftet.checked));
  el.analyser.addEventListener("click", kjorAnalyse);
  // R8: tekst som allerede står i feltene (skrevet før modulen lastet, eller fylt inn
  // av nettleseren uten `input`-hendelse) leses inn, så teller og knapp stemmer.
  // Bekreftelsen gjenopprettes aldri: første tegning setter avkrysningen til
  // tilstandens `false` (AD-2, FR-22). Ingenting leses fra lagring.
  settFelt("cv", el.cv.felt.value);
  settFelt("annonse", el.annonse.felt.value);
  tegn(hentTilstand());
  const status = await hentStatus();
  if (status.ok) {
    settStatus(status.data);
  }
}

start();
