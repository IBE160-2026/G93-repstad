// Kobler sammen siden: tekster, hendelser, API og tegning fra tilstanden.

import { analyser, hentStatus } from "./api.js";
import { tegnForslag } from "./render/forslag.js";
import { tegnKravanalyse } from "./render/kravanalyse.js";
import { forsteFeltMedFeil, tegnSeksjon1 } from "./render/seksjon1.js";
import { kopierUtkast, tegnUtkast } from "./render/utkast.js";
import { tegnVarsel, varselType } from "./render/varsel.js";
import {
  abonner,
  analyseFeilet,
  analyseFullfort,
  hentTilstand,
  lukkFeil,
  redigerUtkast,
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
  forslag: hent("forslag-tittel"),
  seksjon3: { seksjon: hent("seksjon3"), liste: hent("forslagsliste") },
  utkastTittel: hent("utkast-tittel"),
  utkastHjelp: hent("utkast-hjelp"),
  seksjon4: {
    seksjon: hent("seksjon4"),
    felt: hent("utkast"),
    kopier: hent("kopier"),
    status: hent("kopier-status"),
    merke: hent("utkast-merke"),
  },
  varsel: {
    boks: hent("varsel"),
    melding: hent("varsel-melding"),
    provIgjen: hent("prov-igjen"),
    lukk: hent("lukk-varsel"),
  },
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
  el.forslag.textContent = TEKSTER.forslag;
  el.utkastTittel.textContent = TEKSTER.utkast;
  el.utkastHjelp.textContent = TEKSTER.utkastHjelp;
  el.seksjon4.kopier.textContent = TEKSTER.kopier;
  el.varsel.provIgjen.textContent = TEKSTER.provIgjen;
  el.varsel.lukk.textContent = TEKSTER.lukk;
}

function tegn(tilstand) {
  tegnSeksjon1(tilstand, el);
  tegnVarsel(tilstand, el.varsel);
  tegnKravanalyse(tilstand, el.seksjon2);
  tegnForslag(tilstand, el.seksjon3);
  tegnUtkast(tilstand, el.seksjon4);
}

// «Lukk»: bare meldingen fjernes (UX-DR20). Fokus går til hovedknappen, eller til
// bekreftelsen når knappen er deaktivert og ikke kan få fokus.
function lukkVarsel() {
  lukkFeil();
  const maal = el.analyser.disabled ? el.bekreftet : el.analyser;
  maal.focus();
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
  // Startet fra «Prøv igjen» forsvinner knappen med boksen; da er hovedknappen målet.
  let hadde = document.activeElement;
  if (el.varsel.boks.contains(hadde)) {
    hadde = el.analyser;
  }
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
    // Feltfeil (422) har forrang. Ellers får varselboksen fokus (UX-DR20), men bare
    // når fokus falt bort eller sto på knappen som startet; har brukeren selv flyttet
    // fokus under kallet, overstyres det ikke. `role="alert"` meldes uansett.
    if (fokuserFeltfeil()) {
      return;
    }
    const aktiv = document.activeElement;
    if (varselType(hentTilstand()) !== null && (aktiv === document.body || aktiv === hadde)) {
      el.varsel.boks.focus();
    } else {
      gjenopprettFokus(hadde);
    }
  }
}

async function start() {
  // AD-2: gjenopprettes siden fra nettleserens tilbake/fram-cache (bfcache), lastes den
  // på nytt, så tekst, resultater og bekreftelse ikke kommer tilbake. `no-store` gjør
  // bfcache mindre sannsynlig, men er ingen garanti (Story 1.8).
  window.addEventListener("pageshow", (hendelse) => {
    if (hendelse.persisted) {
      location.reload();
    }
  });
  settTekster();
  abonner(tegn);
  el.cv.felt.addEventListener("input", () => settFelt("cv", el.cv.felt.value));
  el.annonse.felt.addEventListener("input", () => settFelt("annonse", el.annonse.felt.value));
  el.bekreftet.addEventListener("change", () => settBekreftet(el.bekreftet.checked));
  el.analyser.addEventListener("click", kjorAnalyse);
  el.seksjon4.felt.addEventListener("input", () => redigerUtkast(el.seksjon4.felt.value));
  // Kopierer teksten slik den står i tilstanden nå, med brukerens endringer (FR-9).
  el.seksjon4.kopier.addEventListener("click", () =>
    kopierUtkast(el.seksjon4, hentTilstand().utkast?.tekst),
  );
  // «Prøv igjen» bruker samme inngang som «Analyser»: feltene slik de er nå, ny
  // lengdekontroll, bekreftelse og én handling om gangen. Ingen automatiske forsøk.
  el.varsel.provIgjen.addEventListener("click", kjorAnalyse);
  el.varsel.lukk.addEventListener("click", lukkVarsel);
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
