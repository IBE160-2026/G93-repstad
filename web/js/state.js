// Én tilstand med fast form (AD-18). Bare handlingene i denne fila endrer den.
// Tilstanden eksporteres aldri direkte; `hentTilstand()` gir en kopi.
// Ingenting lagres utenfor minnet (AD-2).

import { kontroller, lengde, trim } from "./tegn.js";

const tilstand = {
  modus: null, // "vanlig" | "demo" etter GET /api/status
  grenser: null, // fra GET /api/status
  felter: { cv: "", annonse: "" }, // rå feltverdi
  bekreftet: false, // FR-22; personvernbekreftelsen, bare i minnet
  pagaende: null, // null | "analyse" | "utkast"
  feil: null, // null | { omrade: "seksjon1" | "seksjon4", feil: [...] }
  analysert_input: null, // null | { cv, annonse }; settes bare ved vellykket analyse
  siste_analyse_feilet: false, // sann fra mislykket til neste vellykkede analyse (UX-DR9)
  analyse: null, // null | { krav, forslag, antall_nedgradert, metadata }
  utkast: null, // null | { generert_tekst, tekst, basert_paa_forrige_analyse }
  demo: { liste: [], valgt: null, vist: null },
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

export function settStatus(status) {
  tilstand.modus = status.modus;
  tilstand.grenser = { ...status.grenser };
  varsle();
}

// Endring i et felt fjerner feltets egen feilmelding (UX-DR8). Andre feil står.
export function settFelt(navn, verdi) {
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
export function statusmelding(t) {
  if (
    t.pagaende !== null ||
    t.feil !== null ||
    t.siste_analyse_feilet ||
    t.analyse === null ||
    t.analysert_input === null
  ) {
    return null;
  }
  if (t.modus === "vanlig" && t.bekreftet !== true) {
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

export function analyseFullfort(resultat, sendt) {
  tilstand.analysert_input = { cv: sendt.cv, annonse: sendt.annonse };
  tilstand.siste_analyse_feilet = false;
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
}

export function analyseFeilet(feil) {
  tilstand.feil = { omrade: "seksjon1", feil: structuredClone(feil) };
  // Resultater og `analysert_input` fra forrige vellykkede analyse beholdes (FR-21).
  tilstand.siste_analyse_feilet = true;
  tilstand.pagaende = null;
  varsle();
}

// «Lukk» i varselboksen (UX-DR20): fjerner bare meldingen. Felt, bekreftelse,
// resultater og utkast er uendret. Lengdefeil (S0a) står; de har egne regler.
export function lukkFeil() {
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
export function redigerUtkast(tekst) {
  if (tilstand.pagaende !== null || tilstand.utkast === null || typeof tekst !== "string") {
    return;
  }
  const normalisert = tilLf(tekst);
  if (normalisert === tilstand.utkast.tekst) {
    return;
  }
  tilstand.utkast.tekst = normalisert;
  varsle();
}
