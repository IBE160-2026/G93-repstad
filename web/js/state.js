// Én tilstand med fast form (AD-18). Bare handlingene i denne fila endrer den.
// Tilstanden eksporteres aldri direkte; `hentTilstand()` gir en kopi.
// Ingenting lagres utenfor minnet (AD-2).

import { kontroller, lengde, trim } from "./tegn.js";

const LENGDEFEIL = new Set(["for_kort", "for_lang"]);

const tilstand = {
  modus: null, // "vanlig" | "demo" etter GET /api/status
  grenser: null, // fra GET /api/status
  felter: { cv: "", annonse: "" }, // rå feltverdi
  bekreftet: false, // FR-22; personvernbekreftelsen, bare i minnet
  pagaende: null, // null | "analyse" | "utkast"
  // "demoliste" (Story 3.3): GET /api/demo feilet; vises i varselboksen i seksjon 1.
  // "demo" (Story 3.5): GET /api/demo/{id} feilet; `id` er kombinasjonen meldingen gjelder.
  // null | { omrade: "seksjon1" | "seksjon4" | "demoliste", feil: [...] }
  //      | { omrade: "demo", id, feil: [...] }
  feil: null,
  analysert_input: null, // null | { cv, annonse }; settes bare ved vellykket analyse
  siste_analyse_feilet: false, // sann fra mislykket til neste vellykkede analyse (UX-DR9)
  // Avvik fra AD-18 (Story 2.5, beslutningspunkt 1): hvilken KI-handling som sist ble
  // fullført, så statuslinjen kan skille «Nytt søknadsutkast er laget.» fra analysen.
  sist_fullfort: null, // null | "analyse" | "utkast"
  analyse: null, // null | { krav, forslag, antall_nedgradert, metadata }
  utkast: null, // null | { generert_tekst, tekst, basert_paa_forrige_analyse }
  // Utvidelse av AD-18 (Story 3.5, beslutningspunkt 1): `henter` er kombinasjonen som hentes
  // nå. Den låser «Vis analyse» og listen; `pagaende` gjelder fortsatt bare KI-handlinger.
  // liste: Testkombinasjon[]; valgt, vist og henter: "T1"–"T6" | null
  demo: { liste: [], valgt: null, vist: null, henter: null },
};

const abonnenter = new Set();

function varsle() {
  for (const abonnent of abonnenter) {
    abonnent(hentTilstand());
  }
}

function tilLf(tekst) {
  return tekst.replace(/\r\n?/g, "\n");
}

export function hentTilstand() {
  return structuredClone(tilstand);
}

export function abonner(abonnent) {
  abonnenter.add(abonnent);
  return () => abonnenter.delete(abonnent);
}

const MODUSER = new Set(["vanlig", "demo"]);

export function settStatus(status) {
  // Ukjent modus (P2, steg 4) tas ikke inn: siden blir stående som når statuskallet feiler,
  // uten demoelementer og uten mulighet for analyse eller nytt utkast.
  if (!MODUSER.has(status?.modus)) {
    return;
  }
  tilstand.modus = status.modus;
  tilstand.grenser = { ...status.grenser };
  // Demomodus (M0, AD-5): tekst som sto i feltene før status var kjent (for eksempel
  // fylt inn av nettleseren), tas ikke med. Feltene starter tomme og låste.
  if (tilstand.modus === "demo") {
    tilstand.felter = { cv: "", annonse: "" };
    tilstand.bekreftet = false;
    tilstand.feil = null;
  }
  varsle();
}

// Endring i et felt fjerner feltets egen feilmelding (UX-DR8). Andre feil står.
// I demomodus er feltene skrivebeskyttet, og teksten endres ikke (FR-17).
export function settFelt(navn, verdi) {
  // `readonly` på feltene hindrer vanligvis at endringen kommer hit. Vakten er et ekstra
  // lag: kommer det likevel en endring, tegnes siden på nytt, så feltet får tilbake teksten
  // fra tilstanden.
  if (tilstand.modus === "demo") {
    varsle();
    return;
  }
  if (tilstand.pagaende !== null || !(navn in tilstand.felter)) {
    return;
  }
  tilstand.felter[navn] = verdi;
  if (tilstand.feil !== null && tilstand.feil.omrade === "seksjon1") {
    const gjenstaende = tilstand.feil.feil.filter((feil) => feil.felt !== navn);
    tilstand.feil = gjenstaende.length > 0 ? { omrade: "seksjon1", feil: gjenstaende } : null;
  }
  varsle();
}

// Personvernbekreftelsen (FR-22). Gjelder resten av økten og lagres bare i minnet (AD-2).
export function settBekreftet(verdi) {
  tilstand.bekreftet = verdi === true;
  varsle();
}

// Om «Analyser» kan brukes: vanlig modus, ingen KI-handling pågår, bekreftelsen
// er gitt og begge feltene har tekst etter trimming (UX-DR7). Tar en tilstand.
export function kanAnalysere(t) {
  return (
    t.modus === "vanlig" &&
    t.grenser !== null &&
    t.pagaende === null &&
    t.bekreftet === true &&
    lengde(t.felter.cv) > 0 &&
    lengde(t.felter.annonse) > 0
  );
}

// Statuslinjens melding etter en analyse (UX-DR9), avledet av tilstanden og ikke lagret.
// `null` mens et kall pågår, før første analyse, ved feil, etter en mislykket analyse
// også når meldingen er lukket (`siste_analyse_feilet`; ellers ville en tidligere
// vellykket analyse bli meldt som ferdig), når personvernbekreftelsen er fjernet i vanlig modus, og når
// feltene er endret etter siste analyse (meldingen ville da gjelde tekst som ikke
// lenger står der). «oppdatert» bare når et eksisterende utkast
// ble beholdt (`basert_paa_forrige_analyse`); et nytt utkast gir «ferdig» (R2).
// «nytt_utkast» (S4, Story 2.5) når siste fullførte handling var et nytt utkast. Den
// vises også når feltene er endret, fordi utkastet bygger på `analysert_input`, og
// informasjonslinjen i seksjon 4 sier fra om endringen. Ingen melding før noe er
// fullført, eller etter at siste handling feilet (`sist_fullfort === null`).
// `siste_analyse_feilet` og feil i seksjon 1 gjelder bare analysemeldingene: et nytt
// utkast etter en mislykket analyse gir likevel «nytt_utkast» (R1). «nytt_utkast» vises
// i seksjon 4, de andre i seksjon 1 (A1).
export function statusmelding(t) {
  if (
    t.pagaende !== null ||
    t.sist_fullfort === null ||
    t.analyse === null ||
    t.analysert_input === null
  ) {
    return null;
  }
  if (t.modus === "vanlig" && t.bekreftet !== true) {
    return null;
  }
  if (t.sist_fullfort === "utkast") {
    const feilIUtkast = t.feil !== null && t.feil.omrade === "seksjon4";
    return t.utkast !== null && !feilIUtkast ? "nytt_utkast" : null;
  }
  if (t.feil !== null || t.siste_analyse_feilet) {
    return null;
  }
  if (
    trim(t.felter.cv) !== t.analysert_input.cv ||
    trim(t.felter.annonse) !== t.analysert_input.annonse
  ) {
    return null;
  }
  return t.utkast !== null && t.utkast.basert_paa_forrige_analyse ? "oppdatert" : "ferdig";
}

// Eneste inngang til et analysekall. Gir forespørselen som skal sendes, eller
// `null` uten kall når analysen ikke kan startes (AD-6, FR-22) eller lengdekontrollen
// gir feil (AD-14). Lengdefeil legges i `feil` (S0a). Forespørselen har trimmet tekst.
export function startAnalyse() {
  if (!kanAnalysere(tilstand)) {
    return null;
  }
  const lengdefeil = kontroller(tilstand.felter.cv, tilstand.felter.annonse, tilstand.grenser);
  if (lengdefeil.length > 0) {
    tilstand.feil = { omrade: "seksjon1", feil: lengdefeil };
    // Et forsøk på analyse er neste handling: meldingen om nytt utkast fjernes (UX-DR9).
    if (tilstand.sist_fullfort === "utkast") {
      tilstand.sist_fullfort = null;
    }
    varsle();
    return null;
  }
  tilstand.pagaende = "analyse";
  tilstand.feil = null;
  const foresporsel = {
    cv: trim(tilstand.felter.cv),
    annonse: trim(tilstand.felter.annonse),
    med_utkast: tilstand.utkast === null,
  };
  varsle();
  return foresporsel;
}

// Gir `true` når resultatet ble tatt inn. Et svar for en analyse som ikke lenger pågår
// (for eksempel etter bytte til demomodus, Story 3.6), forkastes og gir `false`.
export function analyseFullfort(resultat, sendt) {
  if (tilstand.pagaende !== "analyse") {
    return false;
  }
  tilstand.analysert_input = { cv: sendt.cv, annonse: sendt.annonse };
  tilstand.siste_analyse_feilet = false;
  tilstand.sist_fullfort = "analyse";
  tilstand.analyse = structuredClone({
    krav: resultat.krav,
    // Bare feltene seksjon 3 bruker (AD-20); ekstra felt i svaret lagres ikke (R5).
    forslag: resultat.forslag.map(({ type, krav_ider, forslag, begrunnelse }) => ({
      type,
      krav_ider,
      forslag,
      begrunnelse,
    })),
    antall_nedgradert: resultat.antall_nedgradert,
    metadata: resultat.metadata,
  });
  // Nytt utkast bare når det ble bedt om (FR-10): et eksisterende utkast overskrives aldri.
  if (sendt.med_utkast && resultat.soknadsutkast !== null) {
    const tekst = tilLf(resultat.soknadsutkast);
    tilstand.utkast = { generert_tekst: tekst, tekst, basert_paa_forrige_analyse: false };
  } else if (tilstand.utkast !== null) {
    tilstand.utkast.basert_paa_forrige_analyse = true;
  }
  tilstand.pagaende = null;
  varsle();
  return true;
}

// Gir `true` når feilen ble tatt inn, `false` for en analyse som ikke lenger pågår.
export function analyseFeilet(feil) {
  if (tilstand.pagaende !== "analyse") {
    return false;
  }
  tilstand.feil = { omrade: "seksjon1", feil: structuredClone(feil) };
  // Resultater og `analysert_input` fra forrige vellykkede analyse beholdes (FR-21).
  tilstand.siste_analyse_feilet = true;
  tilstand.sist_fullfort = null;
  tilstand.pagaende = null;
  varsle();
  return true;
}

// «Lukk» i varselboksen (UX-DR20): fjerner bare meldingen. Felt, bekreftelse,
// resultater og utkast er uendret. Lengdefeil (S0a) står; de har egne regler.
export function lukkFeil() {
  // Feil ved henting av demolisten (Story 3.3) eller et lagret svar (Story 3.5) har ingen
  // lengdefeil og fjernes helt.
  if (tilstand.feil !== null && ["demoliste", "demo"].includes(tilstand.feil.omrade)) {
    tilstand.feil = null;
    varsle();
    return;
  }
  if (tilstand.feil === null || tilstand.feil.omrade !== "seksjon1") {
    return;
  }
  const lengdefeil = tilstand.feil.feil.filter((f) => f.type === "for_kort" || f.type === "for_lang");
  tilstand.feil = lengdefeil.length > 0 ? { omrade: "seksjon1", feil: lengdefeil } : null;
  varsle();
}

// Manuell redigering av søknadsutkastet (FR-9): én av handlingene AD-18 tillater å
// endre `utkast`. Låst mens et KI-kall pågår (UX-DR28).
// «Redigert» er avledet som `tekst !== generert_tekst` og lagres ikke, så en tekst
// som settes tilbake til den genererte, regnes ikke lenger som redigert.
// Låst også mens et lagret svar hentes (Story 3.5), så en endring ikke går tapt uten dialog.
export function redigerUtkast(tekst) {
  if (
    tilstand.pagaende !== null ||
    tilstand.demo.henter !== null ||
    tilstand.utkast === null ||
    typeof tekst !== "string"
  ) {
    return;
  }
  const normalisert = tilLf(tekst);
  if (normalisert === tilstand.utkast.tekst) {
    return;
  }
  tilstand.utkast.tekst = normalisert;
  varsle();
}

// --- Nytt søknadsutkast (Story 2.5, FR-11, AD-6, PF-14) ---------------------------

// «Redigert» er avledet: teksten avviker fra det som sist ble generert (AD-18).
export function utkastErRedigert(t) {
  return t.utkast !== null && t.utkast.tekst !== t.utkast.generert_tekst;
}

// Om «Generer nytt søknadsutkast» kan brukes: vanlig modus, ingen KI-handling pågår,
// bekreftelsen er gitt (PF-14), og det finnes et utkast og en vellykket analyse å bygge på.
export function kanGenerere(t) {
  return (
    t.modus === "vanlig" &&
    t.pagaende === null &&
    t.bekreftet === true &&
    t.utkast !== null &&
    t.analyse !== null &&
    t.analysert_input !== null
  );
}

// Informasjonslinjen i seksjon 4 (UX-DR18): feltene, trimmet etter AD-14, avviker fra
// teksten i siste vellykkede analyse. Avledet, ikke lagret; forsvinner etter neste analyse.
export function tekstEndretEtterAnalyse(t) {
  return (
    t.modus === "vanlig" &&
    t.utkast !== null &&
    t.analysert_input !== null &&
    (trim(t.felter.cv) !== t.analysert_input.cv ||
      trim(t.felter.annonse) !== t.analysert_input.annonse)
  );
}

// Eneste inngang til et kall for nytt utkast. Gir forespørselen, eller `null` uten kall.
// Grunnlaget er alltid `analysert_input` og den validerte kravanalysen, aldri feltene
// slik de står nå (AD-6). Kravene sendes med bare de seks feltene i kontrakten (AD-20).
// Dialogen ved redigert utkast håndteres før dette kallet (`main.js`).
// Forespørselen bygges før tilstanden endres, så et ugyldig grunnlag aldri etterlater
// appen låst (R4). Lengdefeil ved feltene (S0a) står til feltet endres (UX-DR8); bare
// varselboksene fjernes (R5).
export function startUtkast() {
  if (!kanGenerere(tilstand)) {
    return null;
  }
  let foresporsel;
  try {
    foresporsel = {
      cv: tilstand.analysert_input.cv,
      annonse: tilstand.analysert_input.annonse,
      krav: tilstand.analyse.krav.map(
        ({ id, tekst, kravtype, status, kildehenvisning, kildehenvisning_ubekreftet }) => ({
          id,
          tekst,
          kravtype,
          status,
          kildehenvisning,
          kildehenvisning_ubekreftet,
        }),
      ),
    };
  } catch {
    return null;
  }
  const feltfeil =
    tilstand.feil !== null && tilstand.feil.omrade === "seksjon1"
      ? tilstand.feil.feil.filter((f) => LENGDEFEIL.has(f.type) && f.felt !== null)
      : [];
  tilstand.feil = feltfeil.length > 0 ? { omrade: "seksjon1", feil: feltfeil } : null;
  tilstand.pagaende = "utkast";
  varsle();
  return foresporsel;
}

// Vellykket nytt utkast (S4): teksten byttes, merket fjernes, og utkastet er uredigert.
// Gir `true` når utkastet ble tatt inn, `false` når ingen generering pågår (Story 3.6).
export function utkastFullfort(resultat) {
  if (tilstand.pagaende !== "utkast") {
    return false;
  }
  const tekst = tilLf(resultat.soknadsutkast);
  tilstand.utkast = { generert_tekst: tekst, tekst, basert_paa_forrige_analyse: false };
  tilstand.sist_fullfort = "utkast";
  tilstand.pagaende = null;
  varsle();
  return true;
}

// Feil ved nytt utkast (E1/E2 i seksjon 4): utkast, merke, analyse og `analysert_input`
// er uendret (FR-19). Gir `true` når feilen ble tatt inn, `false` når ingen generering pågår.
export function utkastFeilet(feil) {
  if (tilstand.pagaende !== "utkast") {
    return false;
  }
  tilstand.feil = { omrade: "seksjon4", feil: structuredClone(feil) };
  tilstand.sist_fullfort = null;
  tilstand.pagaende = null;
  varsle();
  return true;
}

// «Lukk» i varselboksen i seksjon 4 (bare E2): fjerner bare meldingen.
export function lukkUtkastfeil() {
  if (tilstand.feil === null || tilstand.feil.omrade !== "seksjon4") {
    return;
  }
  tilstand.feil = null;
  varsle();
}

// --- Demomodus: listen over testkombinasjoner (Story 3.3, FR-14) ---------------------

// Listen fra GET /api/demo. Tas bare inn i demomodus.
export function settDemoliste(liste) {
  if (tilstand.modus !== "demo" || !Array.isArray(liste)) {
    return;
  }
  tilstand.demo.liste = structuredClone(liste);
  varsle();
}

// GET /api/demo feilet. Vises i varselboksen i seksjon 1 med bare «Lukk» (beslutningspunkt 5).
export function demolisteFeilet(feil) {
  if (tilstand.modus !== "demo") {
    return;
  }
  tilstand.feil = { omrade: "demoliste", feil: structuredClone(feil) };
  varsle();
}

// Et valg fyller **bare** de låste feltene (FR-14, M2). Seksjon 2–4, `analyse`, `utkast`
// og `demo.vist` endres ikke før «Vis analyse» (Story 3.5).
// Dette er eneste vei til feltene i demomodus; `settFelt` endrer dem ikke (FR-17).
// Låst mens et lagret svar hentes (første beskyttelse mot utdaterte svar). Et nytt valg
// fjerner en demofeilmelding (beslutningspunkt 4 i Story 3.5).
export function velgTestkombinasjon(id) {
  if (tilstand.modus !== "demo" || tilstand.pagaende !== null || tilstand.demo.henter !== null) {
    return;
  }
  const valgt = tilstand.demo.liste.find((kombinasjon) => kombinasjon.id === id);
  if (valgt === undefined) {
    return;
  }
  tilstand.felter = { cv: valgt.cv, annonse: valgt.annonse };
  tilstand.demo.valgt = valgt.id;
  if (tilstand.feil !== null && tilstand.feil.omrade === "demo") {
    tilstand.feil = null;
  }
  varsle();
}

// Den valgte testkombinasjonen, eller `null`. Tar en tilstand.
export function valgtTestkombinasjon(t) {
  return t.demo.liste.find((kombinasjon) => kombinasjon.id === t.demo.valgt) ?? null;
}

// «Vis analyse» er aktiv når en tilgjengelig testkombinasjon er valgt og ikke allerede
// vises (EXPERIENCE.md), og ingen henting pågår (Story 3.5, beslutningspunkt 1).
export function kanViseAnalyse(t) {
  const valgt = valgtTestkombinasjon(t);
  return (
    t.modus === "demo" &&
    t.pagaende === null &&
    t.demo.henter === null &&
    valgt !== null &&
    valgt.tilgjengelig === true &&
    t.demo.vist !== valgt.id
  );
}

// --- Demomodus: visning av lagrede svar (Story 3.5, FR-15, FR-16, AD-18) -----------------
//
// Rekkefølgen er lås → hent → valider → kontroller tilstanden → erstatt. Seksjon 2–4
// byttes bare av `lagretVist` etter et gyldig svar; ved feil er alt uendret.

// Eneste inngang til en henting. Gir id-en som skal hentes, eller `null` uten kall. Setter
// låsen (`demo.henter`), så gjentatte klikk aldri gir flere samtidige forespørsler.
export function startVisLagret() {
  if (!kanViseAnalyse(tilstand)) {
    return null;
  }
  const id = tilstand.demo.valgt;
  tilstand.demo.henter = id;
  if (tilstand.feil !== null && tilstand.feil.omrade === "demo") {
    tilstand.feil = null;
  }
  varsle();
  return id;
}

// Svaret gjelder fortsatt det brukeren ba om (andre beskyttelse mot utdaterte svar):
// demomodus, denne hentingen pågår, og kombinasjonen er fortsatt valgt.
function gjelderHenting(id) {
  return tilstand.modus === "demo" && tilstand.demo.henter === id && tilstand.demo.valgt === id;
}

// Et validert lagret svar (M1): erstatter analysen og utkastet (AD-18: lagret svar erstatter
// utkastet, `basert_paa_forrige_analyse = false`). `analysert_input` forblir `null`, fordi
// det ikke finnes noe KI-grunnlag i demomodus. Gir `true` når svaret ble vist; et
// utdatert svar forkastes stille.
export function lagretVist(id, resultat) {
  if (!gjelderHenting(id)) {
    if (tilstand.demo.henter === id) {
      tilstand.demo.henter = null;
      varsle();
    }
    return false;
  }
  tilstand.analyse = structuredClone({
    krav: resultat.krav,
    forslag: resultat.forslag.map(({ type, krav_ider, forslag, begrunnelse }) => ({
      type,
      krav_ider,
      forslag,
      begrunnelse,
    })),
    antall_nedgradert: resultat.antall_nedgradert,
    metadata: resultat.metadata,
  });
  const tekst = tilLf(resultat.soknadsutkast);
  tilstand.utkast = { generert_tekst: tekst, tekst, basert_paa_forrige_analyse: false };
  tilstand.analysert_input = null;
  tilstand.siste_analyse_feilet = false;
  tilstand.sist_fullfort = null;
  tilstand.demo.vist = id;
  tilstand.demo.henter = null;
  if (tilstand.feil !== null && tilstand.feil.omrade === "demo") {
    tilstand.feil = null;
  }
  varsle();
  return true;
}

// Hentingen feilet: bare meldingen settes. Resultater, utkast (også et redigert utkast
// etter «Erstatt») og `demo.vist` er uendret. Gir `true` når meldingen ble satt.
export function lagretFeilet(id, feil) {
  if (!gjelderHenting(id)) {
    if (tilstand.demo.henter === id) {
      tilstand.demo.henter = null;
      varsle();
    }
    return false;
  }
  tilstand.demo.henter = null;
  tilstand.feil = { omrade: "demo", id, feil: structuredClone(feil) };
  varsle();
  return true;
}

// «Behold mitt utkast» i M2: valget og feltene settes tilbake til kombinasjonen som vises.
// Resultatene og utkastet er uendret, og ingenting hentes.
export function forkastValg() {
  if (tilstand.modus !== "demo" || tilstand.demo.henter !== null || tilstand.demo.vist === null) {
    return;
  }
  const vist = tilstand.demo.liste.find((kombinasjon) => kombinasjon.id === tilstand.demo.vist);
  if (vist === undefined) {
    return;
  }
  tilstand.felter = { cv: vist.cv, annonse: vist.annonse };
  tilstand.demo.valgt = vist.id;
  varsle();
}

// --- Bytte til demomodus etter E2 (Story 3.6, FR-18, AD-5, D1) -----------------------

// Om E2 (`ugyldig_nokkel`) vises nå, i seksjon 1 eller 4. Tar en tilstand.
// Feilen velges som i varselboksen (`varselType`): i seksjon 1 den første som ikke er en
// lengdefeil, i seksjon 4 den første. Knappen og byttet følger dermed samme regel, så en
// skjult knapp aldri kan utløse byttet (P1, steg 4).
export function viserUgyldigNokkel(t) {
  if (t.modus !== "vanlig" || t.feil === null || !Array.isArray(t.feil.feil)) {
    return false;
  }
  let vist;
  if (t.feil.omrade === "seksjon1") {
    vist = t.feil.feil.find((f) => !LENGDEFEIL.has(f?.type));
  } else if (t.feil.omrade === "seksjon4") {
    vist = t.feil.feil[0];
  }
  return vist?.type === "ugyldig_nokkel";
}

// «Gå til demomodus»: bare brukerens valg ved E2, aldri automatisk. Hele tilstanden fra
// vanlig modus nullstilles til M0 (D1), modusen blir `"demo"`, og `grenser` beholdes.
// Byttet gjelder bare nettleseren: serveren står fortsatt i vanlig modus, og ny innlasting
// gir vanlig modus igjen. Gir `true` ved bytte, ellers `false` uten endring (også ved
// gjentatte klikk, siden modusen da er demo). `pagaende = null` gjør at svar på kall som
// fortsatt er underveis, forkastes av handlingene for fullført og feilet.
export function gaaTilDemomodus() {
  if (!viserUgyldigNokkel(tilstand)) {
    return false;
  }
  tilstand.modus = "demo";
  tilstand.felter = { cv: "", annonse: "" };
  tilstand.bekreftet = false;
  tilstand.feil = null;
  tilstand.pagaende = null;
  tilstand.analysert_input = null;
  tilstand.siste_analyse_feilet = false;
  tilstand.sist_fullfort = null;
  tilstand.analyse = null;
  tilstand.utkast = null;
  tilstand.demo = { liste: [], valgt: null, vist: null, henter: null };
  varsle();
  return true;
}
