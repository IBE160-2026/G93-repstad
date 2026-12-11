// Kobler sammen siden: tekster, hendelser, API og tegning fra tilstanden.

import { analyser, hentStatus } from "./api.js";
import { tegnKravanalyse } from "./render/kravanalyse.js";
import {
  abonner,
  analyseFeilet,
  analyseFullfort,
  hentTilstand,
  settFelt,
  settStatus,
  startAnalyse,
} from "./state.js";
import { TEKSTER } from "./tekster.js";

const el = {
  seksjon1: document.getElementById("seksjon1-overskrift"),
  cvEtikett: document.getElementById("cv-etikett"),
  annonseEtikett: document.getElementById("annonse-etikett"),
  cv: document.getElementById("cv"),
  annonse: document.getElementById("annonse"),
  analyser: document.getElementById("analyser"),
  seksjon2: document.getElementById("seksjon2"),
  kravanalyse: document.getElementById("kravanalyse-overskrift"),
  kravListe: document.getElementById("krav-liste"),
};

function settTekster() {
  el.seksjon1.textContent = TEKSTER.seksjon1;
  el.cvEtikett.textContent = TEKSTER.cvEtikett;
  el.annonseEtikett.textContent = TEKSTER.annonseEtikett;
  el.cv.placeholder = TEKSTER.cvPlassholder;
  el.annonse.placeholder = TEKSTER.annonsePlassholder;
  el.analyser.textContent = TEKSTER.analyser;
  el.kravanalyse.textContent = TEKSTER.kravanalyse;
}

function tegn(tilstand) {
  const last = tilstand.pagaende !== null;
  el.cv.readOnly = last;
  el.annonse.readOnly = last;
  el.analyser.disabled = last || tilstand.modus !== "vanlig";
  tegnKravanalyse(tilstand, el.seksjon2, el.kravListe);
}

async function kjorAnalyse() {
  const foresporsel = startAnalyse();
  if (foresporsel === null) {
    return;
  }
  const svar = await analyser(foresporsel);
  if (svar.ok) {
    analyseFullfort(svar.data, foresporsel);
  } else {
    analyseFeilet(svar.feil);
  }
}

async function start() {
  settTekster();
  abonner(tegn);
  el.cv.addEventListener("input", () => settFelt("cv", el.cv.value));
  el.annonse.addEventListener("input", () => settFelt("annonse", el.annonse.value));
  el.analyser.addEventListener("click", kjorAnalyse);
  tegn(hentTilstand());
  const status = await hentStatus();
  if (status.ok) {
    settStatus(status.data);
  }
}

start();
