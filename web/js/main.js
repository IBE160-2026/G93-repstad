// Kobler sammen siden: tekster, hendelser, API og tegning fra tilstanden.

import { analyser, hentDemoliste, hentLagret, hentStatus, lagSoknadsutkast } from "./api.js";
import { tegnDemobanner } from "./render/demobanner.js";
import { tegnDemoliste } from "./render/demoliste.js";
import { tegnForslag } from "./render/forslag.js";
import { tegnKravanalyse } from "./render/kravanalyse.js";
import { forsteFeltMedFeil, tegnSeksjon1 } from "./render/seksjon1.js";
import { kopierUtkast, nullstillKopistatus, tegnUtkast } from "./render/utkast.js";
import { tegnVarsel, varselType } from "./render/varsel.js";
import {
  abonner,
  analyseFeilet,
  analyseFullfort,
  demolisteFeilet,
  forkastValg,
  gaaTilDemomodus,
  hentTilstand,
  kanGenerere,
  kanViseAnalyse,
  lagretFeilet,
  lagretVist,
  lukkFeil,
  lukkUtkastfeil,
  redigerUtkast,
  settBekreftet,
  settDemoliste,
  settFelt,
  settStatus,
  startAnalyse,
  startUtkast,
  startVisLagret,
  utkastErRedigert,
  utkastFeilet,
  utkastFullfort,
  velgTestkombinasjon,
} from "./state.js";
import { TEKSTER } from "./tekster.js";

const hent = (id) => document.getElementById(id);

const el = {
  demobanner: hent("demobanner"),
  demobannerUthevet: hent("demobanner-uthevet"),
  demobannerTekst: hent("demobanner-tekst"),
  laastForklaring: hent("laast-forklaring"),
  laastIkon: hent("laast-ikon"),
  laastTekst: hent("laast-tekst"),
  visAnalyse: hent("vis-analyse"),
  demoHjelp: hent("demo-hjelp"),
  demoliste: { liste: hent("demoliste"), rutenett: hent("demoliste-rutenett") },
  ingenLagret: hent("ingen-lagret"),
  seksjon1Overskrift: hent("seksjon1-overskrift"),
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
  seksjon2: {
    seksjon: hent("seksjon2"),
    metadata: hent("metadata"),
    forklaring: hent("statusforklaring"),
    grupper: hent("kravgrupper"),
  },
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
    generer: hent("generer"),
    demoHjelp: hent("generer-demo-hjelp"),
    info: hent("utkast-info"),
    spinner: hent("spinner-utkast"),
    statuslinje: hent("statuslinje-utkast"),
  },
  varsel: {
    boks: hent("varsel"),
    melding: hent("varsel-melding"),
    provIgjen: hent("prov-igjen"),
    gaaTilDemo: hent("gaa-til-demo"),
    lukk: hent("lukk-varsel"),
  },
  varselUtkast: {
    boks: hent("varsel-utkast"),
    melding: hent("varsel-utkast-melding"),
    provIgjen: hent("prov-igjen-utkast"),
    gaaTilDemo: hent("gaa-til-demo-utkast"),
    lukk: hent("lukk-varsel-utkast"),
  },
  dialog: {
    dialog: hent("erstatt-dialog"),
    tittel: hent("erstatt-tittel"),
    tekst: hent("erstatt-tekst"),
    behold: hent("behold"),
    erstatt: hent("erstatt"),
  },
};

function settTekster() {
  el.appnavn.textContent = TEKSTER.appnavn;
  el.topptekst.textContent = TEKSTER.topptekst;
  el.cvEtikett.textContent = TEKSTER.cvEtikett;
  el.annonseEtikett.textContent = TEKSTER.annonseEtikett;
  el.personvernTittel.textContent = TEKSTER.personvernTittel;
  el.personvernTekst.textContent = TEKSTER.personvernTekst;
  el.bekreftelse.textContent = TEKSTER.bekreftelse;
  el.hjelp.textContent = TEKSTER.analyserHjelp;
  el.demobannerUthevet.textContent = TEKSTER.demobannerUthevet;
  el.demobannerTekst.textContent = TEKSTER.demobanner;
  el.laastIkon.textContent = TEKSTER.laastIkon;
  el.laastTekst.textContent = TEKSTER.laastForklaring;
  el.visAnalyse.textContent = TEKSTER.visAnalyse;
  el.demoHjelp.textContent = TEKSTER.kreverVanligModus;
  el.analyser.textContent = TEKSTER.analyser;
  el.kravanalyse.textContent = TEKSTER.kravanalyse;
  el.forslag.textContent = TEKSTER.forslag;
  el.utkastTittel.textContent = TEKSTER.utkast;
  el.utkastHjelp.textContent = TEKSTER.utkastHjelp;
  el.seksjon4.kopier.textContent = TEKSTER.kopier;
  el.varsel.provIgjen.textContent = TEKSTER.provIgjen;
  el.varsel.gaaTilDemo.textContent = TEKSTER.gaaTilDemo;
  el.varsel.lukk.textContent = TEKSTER.lukk;
  el.seksjon4.generer.textContent = TEKSTER.generer;
  el.seksjon4.demoHjelp.textContent = TEKSTER.kreverVanligModus;
  el.varselUtkast.provIgjen.textContent = TEKSTER.provIgjen;
  el.varselUtkast.gaaTilDemo.textContent = TEKSTER.gaaTilDemo;
  el.varselUtkast.lukk.textContent = TEKSTER.lukk;
  el.dialog.tittel.textContent = TEKSTER.dialogTittel;
  el.dialog.tekst.textContent = TEKSTER.dialogTekst;
  el.dialog.behold.textContent = TEKSTER.behold;
  el.dialog.erstatt.textContent = TEKSTER.erstatt;
}

function tegn(tilstand) {
  tegnDemobanner(tilstand, el.demobanner);
  tegnDemoliste(tilstand, el.demoliste);
  tegnSeksjon1(tilstand, el);
  // Feil ved henting av demolisten (Story 3.3) og av et lagret svar (Story 3.5) vises i
  // samme varselboks som analysefeil.
  const omrade = tilstand.feil?.omrade;
  tegnVarsel(tilstand, el.varsel, omrade === "demoliste" || omrade === "demo" ? omrade : "seksjon1");
  tegnKravanalyse(tilstand, el.seksjon2);
  tegnForslag(tilstand, el.seksjon3);
  tegnVarsel(tilstand, el.varselUtkast, "seksjon4");
  tegnUtkast(tilstand, el.seksjon4);
}

// «Lukk»: bare meldingen fjernes (UX-DR20). Fokus går til hovedknappen, eller til
// bekreftelsen når knappen er deaktivert og ikke kan få fokus.
function lukkVarsel() {
  lukkFeil();
  // I demomodus er både knappen og bekreftelsen utilgjengelige; fokus går til overskriften.
  const maal =
    hentTilstand().modus === "demo"
      ? el.seksjon1Overskrift
      : el.analyser.disabled
        ? el.bekreftet
        : el.analyser;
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
  // Et svar for en analyse som ikke lenger pågår (for eksempel etter bytte til
  // demomodus, Story 3.6), endrer verken tilstand, visning eller fokus.
  if (svar.ok) {
    if (!analyseFullfort(svar.data, foresporsel)) {
      return;
    }
    if (forste) {
      // UX-DR30: bare etter første analyse rulles det og fokus flyttes.
      el.kravanalyseOverskrift.scrollIntoView({ block: "start" });
      el.kravanalyseOverskrift.focus({ preventScroll: true });
    } else {
      gjenopprettFokus(hadde);
    }
  } else {
    if (!analyseFeilet(svar.feil)) {
      return;
    }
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

// --- Nytt søknadsutkast (Story 2.5) ---------------------------------------------------

// Knappen som åpnet dialogen; fokus går tilbake dit når dialogen lukkes (UX-DR19).
let dialogApner = null;
// Hva dialogen gjelder: nytt utkast (Story 2.5) eller «Vis analyse» i M2 (Story 3.5).
// `erstatt` kjøres ved «Erstatt», `behold` ved «Behold mitt utkast», Esc og klikk utenfor.
let dialogHandling = null;

function apneDialog(apner, handling) {
  dialogApner = apner;
  dialogHandling = handling;
  el.dialog.dialog.showModal();
  el.dialog.behold.focus();
}

// Én generering: kall → tilstand → fokus. Fokus og rulling står ved suksess (som S3);
// knappen mister fokus mens den er låst og får det tilbake. Ved feil får varselboksen
// i seksjon 4 fokus, med samme regler som i seksjon 1.
async function genererNa() {
  // Fokusmålet er alltid hovedknappen: startet fra «Prøv igjen» forsvinner den knappen
  // med boksen, og startet fra dialogen er dialogen lukket (`apner` er bare for dialogen).
  const hadde = el.seksjon4.generer;
  const foresporsel = startUtkast();
  if (foresporsel === null) {
    // Ingen kall og ingen lås (R4); fokus havner aldri på en lukket dialog.
    fokusPaaGenerer();
    return;
  }
  const svar = await lagSoknadsutkast(foresporsel);
  // Som i analysen: et utdatert svar eller en utdatert feil (Story 3.6) endrer ingenting.
  if (svar.ok) {
    if (!utkastFullfort(svar.data)) {
      return;
    }
    // Et nytt utkast med samme tekst som før nullstiller også kopistatusen (punkt 5).
    nullstillKopistatus(el.seksjon4);
    gjenopprettFokus(hadde);
    return;
  }
  if (!utkastFeilet(svar.feil)) {
    return;
  }
  const aktiv = document.activeElement;
  if (aktiv === document.body || aktiv === hadde) {
    el.varselUtkast.boks.focus();
  } else {
    gjenopprettFokus(hadde);
  }
}

// «Generer nytt søknadsutkast» og «Prøv igjen» i seksjon 4: uredigert utkast gir kall
// direkte, redigert utkast åpner dialogen først (FR-11). Uten bekreftelse (PF-14) eller
// mens noe pågår gjøres ingenting; knappene er da også deaktivert.
function kjorUtkast(apner) {
  const tilstand = hentTilstand();
  if (!kanGenerere(tilstand)) {
    return;
  }
  if (utkastErRedigert(tilstand)) {
    apneDialog(apner, { erstatt: genererNa, behold: () => {} });
    return;
  }
  genererNa();
}

// Lukker dialogen. «Behold» (også Esc og klikk utenfor) gir ingen kall; fokus går
// tilbake til knappen som åpnet den. «Erstatt» starter handlingen dialogen gjelder.
// I M2 setter «Behold» valget tilbake, og «Vis analyse» blir da deaktivert; fokus går
// i stedet til den valgte radioknappen (UX-DR19 kan ikke gi fokus til en deaktivert knapp).
function lukkDialog(valg) {
  const apner = dialogApner;
  const handling = dialogHandling;
  dialogApner = null;
  dialogHandling = null;
  if (el.dialog.dialog.open) {
    el.dialog.dialog.close();
  }
  if (handling === null) {
    return;
  }
  if (valg === "erstatt") {
    handling.erstatt();
    return;
  }
  handling.behold();
  if (apner instanceof HTMLElement && !apner.disabled) {
    apner.focus();
  } else {
    el.demoliste.rutenett.querySelector("input:checked")?.focus();
  }
}

// --- Visning av lagrede svar (Story 3.5, M1, M2) ---------------------------------------

// Én henting: lås → hent → valider (api.js) → kontroller tilstanden og erstatt (state.js).
// Ved suksess rulles det til «2 Kravanalyse», som får fokus (som S2). Ved feil får
// varselboksen fokus; resultater og utkast er uendret.
async function visLagretNa() {
  const id = startVisLagret();
  if (id === null) {
    return;
  }
  const svar = await hentLagret(id);
  if (svar.ok) {
    if (lagretVist(id, svar.data)) {
      nullstillKopistatus(el.seksjon4);
      el.kravanalyseOverskrift.scrollIntoView({ block: "start" });
      el.kravanalyseOverskrift.focus({ preventScroll: true });
    }
    return;
  }
  if (lagretFeilet(id, svar.feil)) {
    el.varsel.boks.focus();
  }
}

// «Vis analyse»: redigert utkast åpner dialogen først (M2, FR-11). Ellers hentes svaret
// med en gang. Ingenting skjer mens en henting pågår (`kanViseAnalyse`).
function visAnalyse() {
  const tilstand = hentTilstand();
  if (!kanViseAnalyse(tilstand)) {
    return;
  }
  if (utkastErRedigert(tilstand)) {
    apneDialog(el.visAnalyse, { erstatt: visLagretNa, behold: forkastValg });
    return;
  }
  visLagretNa();
}

function koblDialog() {
  const { dialog, behold, erstatt } = el.dialog;
  // Andre klikk i et dobbeltklikk på «Generer» (`detail > 1`) lander i dialogen som
  // nettopp åpnet seg. Det velger ingenting og lukker den ikke (R3).
  behold.addEventListener("click", (hendelse) => {
    if (hendelse.detail <= 1) {
      lukkDialog("behold");
    }
  });
  erstatt.addEventListener("click", (hendelse) => {
    if (hendelse.detail <= 1) {
      lukkDialog("erstatt");
    }
  });
  // Esc: nettleserens `cancel` erstattes av «Behold».
  dialog.addEventListener("cancel", (hendelse) => {
    hendelse.preventDefault();
    lukkDialog("behold");
  });
  // Klikk utenfor: klikket treffer `<dialog>` selv utenfor innholdsboksen (sløret).
  // Både trykket og slippet må være utenfor, så å dra fra innholdet og slippe på
  // sløret ikke lukker dialogen, og andre klikk i et dobbeltklikk teller ikke (R3).
  const erUtenfor = (hendelse) => {
    if (hendelse.target !== dialog) {
      return false;
    }
    const r = dialog.getBoundingClientRect();
    return (
      hendelse.clientX < r.left ||
      hendelse.clientX > r.right ||
      hendelse.clientY < r.top ||
      hendelse.clientY > r.bottom
    );
  };
  let trykkUtenfor = false;
  dialog.addEventListener("pointerdown", (hendelse) => {
    trykkUtenfor = erUtenfor(hendelse);
  });
  dialog.addEventListener("click", (hendelse) => {
    const lukk = trykkUtenfor && erUtenfor(hendelse) && hendelse.detail <= 1;
    trykkUtenfor = false;
    if (lukk) {
      lukkDialog("behold");
      return;
    }
    // Et klikk som ikke lukker (dobbeltklikk, dra og slipp, klikk på teksten), skal ikke
    // ta fokus ut av knappene i dialogen (UX-DR19).
    const aktiv = document.activeElement;
    if (aktiv !== behold && aktiv !== erstatt) {
      behold.focus();
    }
  });
  // Lukkes dialogen på en annen måte (for eksempel av nettleseren uten `cancel`),
  // ryddes det likevel, og fokus går tilbake (R3).
  // En `close`-hendelse som kommer etter at dialogen er åpnet på nytt, gjelder forrige
  // lukking og ignoreres (Story 5.2).
  dialog.addEventListener("close", () => {
    if (dialogHandling !== null && !dialog.open) {
      lukkDialog("behold");
    }
  });
  // Fokus holdes inne i dialogen: Tab og Shift+Tab går rundt mellom de to knappene.
  dialog.addEventListener("keydown", (hendelse) => {
    // Holdes Enter eller mellomrom inne fra «Generer», velger gjentatte tastetrykk
    // ingenting i dialogen (R3).
    if (hendelse.repeat && (hendelse.key === "Enter" || hendelse.key === " ")) {
      hendelse.preventDefault();
      return;
    }
    if (hendelse.key !== "Tab") {
      return;
    }
    const forste = behold;
    const siste = erstatt;
    if (hendelse.shiftKey && document.activeElement === forste) {
      hendelse.preventDefault();
      siste.focus();
    } else if (!hendelse.shiftKey && document.activeElement === siste) {
      hendelse.preventDefault();
      forste.focus();
    }
  });
}

// Fokus til «Generer», eller til bekreftelsen når knappen er deaktivert.
function fokusPaaGenerer() {
  const maal = el.seksjon4.generer.disabled ? el.bekreftet : el.seksjon4.generer;
  maal.focus();
}

// «Lukk» i seksjon 4 (bare E2): bare meldingen fjernes, og fokus går til knappen, eller
// til bekreftelsen når knappen er deaktivert.
function lukkVarselUtkast() {
  lukkUtkastfeil();
  fokusPaaGenerer();
}

// GET /api/demo, ved oppstart i demomodus (Story 3.3) og ved bytte etter E2 (Story 3.6).
// Feiler den, vises meldingen fra 3.3 med bare «Lukk»; ny henting er utsatt til Epic 5.
async function lastDemoliste() {
  const demoliste = await hentDemoliste();
  if (demoliste.ok) {
    settDemoliste(demoliste.data.testkombinasjoner);
  } else {
    demolisteFeilet(demoliste.feil);
  }
}

// «Gå til demomodus» ved E2 (Story 3.6, FR-18): bare brukerens valg. Tilstanden nullstilles
// i `state.js`; her nullstilles kopistatusen (en kopiering som ikke er ferdig, forkastes),
// siden rulles til toppen så banneret vises, og fokus går til overskriften i seksjon 1.
// Listen hentes bare når byttet faktisk skjedde, så gjentatte klikk gir én henting.
// Utklippstavlen i operativsystemet røres ikke.
function velgDemomodus() {
  if (!gaaTilDemomodus()) {
    return;
  }
  nullstillKopistatus(el.seksjon4);
  window.scrollTo(0, 0);
  el.seksjon1Overskrift.focus({ preventScroll: true });
  lastDemoliste();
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
  // Valg med klikk, mellomrom eller piltast gir `change` på radioknappen (FR-14).
  el.demoliste.rutenett.addEventListener("change", (hendelse) => {
    if (hendelse.target.name === "testkombinasjon") {
      velgTestkombinasjon(hendelse.target.value);
    }
  });
  // «Vis analyse» (Story 3.5): lagret svar, med dialog først når utkastet er redigert (M2).
  el.visAnalyse.addEventListener("click", visAnalyse);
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
  el.varsel.gaaTilDemo.addEventListener("click", velgDemomodus);
  el.seksjon4.generer.addEventListener("click", () => kjorUtkast(el.seksjon4.generer));
  // «Prøv igjen» i seksjon 4 går samme vei som knappen: bekreftelse, én handling, og
  // dialog først når utkastet er redigert (FR-11, Story 2.5 punkt 3).
  el.varselUtkast.provIgjen.addEventListener("click", () =>
    kjorUtkast(el.varselUtkast.provIgjen),
  );
  el.varselUtkast.lukk.addEventListener("click", lukkVarselUtkast);
  el.varselUtkast.gaaTilDemo.addEventListener("click", velgDemomodus);
  koblDialog();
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
  // Listen hentes bare i demomodus (Story 3.3).
  if (hentTilstand().modus === "demo") {
    await lastDemoliste();
  }
}

start();
