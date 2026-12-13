// Eneste sted som kaller `fetch` (AD-18). Leser alltid kroppen og bruker `feil`
// når den finnes, uavhengig av status (AD-10).

export const FRIST_MS = 70_000;
let fristMs = FRIST_MS;

// Lar tester sette en lavere frist (AD-11).
export function settFristMs(ms) {
  fristMs = ms;
}

function feil(type) {
  return { ok: false, feil: [{ type, felt: null, grense: null, lengde: null }] };
}

const LENGDEFEIL = new Set(["for_kort", "for_lang"]);

function erObjekt(verdi) {
  return verdi !== null && typeof verdi === "object" && !Array.isArray(verdi);
}

function erTall(verdi) {
  return Number.isInteger(verdi) && verdi >= 0;
}

// Feillista fra serveren følger AD-10: ett element, eller to lengdefeil (CV først).
// Lengdefeil må ha felt og heltall, slik at grensesnittet aldri viser NaN eller
// feil felt. Unntak, bare for `/api/soknadsutkast` (`kravgrense`): én `for_lang` med
// `felt: null` (kravgrensene, Story 2.4), også med heltall. Den vises aldri som
// feltfeil. Fra `/api/analyse` ville den ikke vist noe, så der er den ukjent form (R2).
// Ukjent form behandles som `server_utilgjengelig`, som andre ukjente svar.
function harFeilform(feil, kravgrense) {
  if (!Array.isArray(feil) || feil.length < 1 || feil.length > 2) {
    return false;
  }
  if (!feil.every((f) => erObjekt(f) && typeof f.type === "string")) {
    return false;
  }
  const lengdefeil = feil.filter((f) => LENGDEFEIL.has(f.type));
  if (lengdefeil.length === 0) {
    return feil.length === 1;
  }
  // Bare `for_lang` uten felt finnes (kravgrensene); `for_kort` krever alltid felt.
  if (kravgrense && feil.length === 1 && feil[0].felt === null) {
    return feil[0].type === "for_lang" && erTall(feil[0].grense) && erTall(feil[0].lengde);
  }
  const felt = feil.map((f) => f.felt).join(",");
  return (
    lengdefeil.length === feil.length &&
    ["cv", "annonse", "cv,annonse"].includes(felt) &&
    feil.every((f) => erTall(f.grense) && erTall(f.lengde))
  );
}

async function kall(sti, init = {}, kravgrense = false) {
  const avbryter = new AbortController();
  const tidtaker = setTimeout(() => avbryter.abort(), fristMs);
  try {
    let svar;
    try {
      svar = await fetch(sti, { ...init, signal: avbryter.signal });
    } catch {
      return feil(avbryter.signal.aborted ? "tidsavbrudd" : "server_utilgjengelig");
    }
    let data;
    try {
      data = await svar.json();
    } catch {
      return feil(avbryter.signal.aborted ? "tidsavbrudd" : "server_utilgjengelig");
    }
    if (erObjekt(data) && Object.hasOwn(data, "feil")) {
      return harFeilform(data.feil, kravgrense)
        ? { ok: false, feil: data.feil }
        : feil("server_utilgjengelig");
    }
    if (svar.ok && data !== null && typeof data === "object") {
      return { ok: true, data };
    }
    return feil("server_utilgjengelig");
  } finally {
    clearTimeout(tidtaker);
  }
}

export function hentStatus() {
  return kall("/api/status");
}

// Hvert forslag må ha formen seksjon 3 tegner (Story 2.1, R4). Backend validerer
// strengt; dette hindrer bare at et svar som bryter kontrakten, får tegningen til å
// krasje etter at tilstanden er byttet.
function harForslagsform(forslag) {
  return (
    erObjekt(forslag) &&
    typeof forslag.type === "string" &&
    Array.isArray(forslag.krav_ider) &&
    forslag.krav_ider.every((id) => typeof id === "string") &&
    typeof forslag.forslag === "string" &&
    typeof forslag.begrunnelse === "string"
  );
}

// Et vellykket svar med ukjent form behandles som `server_utilgjengelig` (AD-10), og
// tidligere resultater beholdes. Tåler alle JSON-verdier uten å kaste unntak.
function harAnalyseform(data) {
  return (
    erObjekt(data) &&
    Array.isArray(data.krav) &&
    data.krav.every(erObjekt) &&
    Array.isArray(data.forslag) &&
    data.forslag.every(harForslagsform) &&
    Object.hasOwn(data, "soknadsutkast") &&
    (data.soknadsutkast === null ||
      (typeof data.soknadsutkast === "string" && data.soknadsutkast.trim() !== ""))
  );
}

export async function analyser(foresporsel) {
  const svar = await kall("/api/analyse", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(foresporsel),
  });
  if (svar.ok && !harAnalyseform(svar.data)) {
    return feil("server_utilgjengelig");
  }
  return svar;
}

// Svaret på nytt søknadsutkast (AD-20): nøyaktig `soknadsutkast` (ikke-tom tekst) og
// `metadata` (objekt); ekstra felt avvises som i I/O-matrisen (R7). Et svar som
// bryter kontrakten, gir `server_utilgjengelig`, og utkastet beholdes (Story 2.5).
function harUtkastform(data) {
  return (
    erObjekt(data) &&
    Object.keys(data).length === 2 &&
    typeof data.soknadsutkast === "string" &&
    data.soknadsutkast.trim() !== "" &&
    erObjekt(data.metadata)
  );
}

export async function lagSoknadsutkast(foresporsel) {
  const init = {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(foresporsel),
  };
  const svar = await kall("/api/soknadsutkast", init, true);
  if (svar.ok && !harUtkastform(svar.data)) {
    return feil("server_utilgjengelig");
  }
  return svar;
}

// Demolisten (AD-20, Story 3.3): nøyaktig `testkombinasjoner`, og hver post nøyaktig de
// sju feltene med riktige typer. Ukjent form gir `server_utilgjengelig`, som andre
// ukjente svar, så tegningen aldri bygger på et svar som bryter kontrakten.
// Nøyaktig T1–T6 i rekkefølge (P1, steg 4): tom, ufullstendig, utvidet eller omstokket
// liste gir `server_utilgjengelig`, ikke en tom eller feil liste.
const DEMO_IDER = ["T1", "T2", "T3", "T4", "T5", "T6"];
const TESTKOMBINASJONSFELT = ["annonse", "beskrivelse", "cv", "id", "sprakscenario", "tilgjengelig", "tittel"];

// Tittel og beskrivelse må ha innhold, ellers får alternativet et tomt navn (P1).
function erTekst(verdi) {
  return typeof verdi === "string" && verdi.trim() !== "";
}

function harTestkombinasjonsform(kombinasjon) {
  return (
    erObjekt(kombinasjon) &&
    Object.keys(kombinasjon).sort().join(",") === TESTKOMBINASJONSFELT.join(",") &&
    /^T[1-6]$/.test(kombinasjon.id) &&
    erTekst(kombinasjon.tittel) &&
    erTekst(kombinasjon.beskrivelse) &&
    typeof kombinasjon.sprakscenario === "boolean" &&
    typeof kombinasjon.cv === "string" &&
    typeof kombinasjon.annonse === "string" &&
    typeof kombinasjon.tilgjengelig === "boolean"
  );
}

function harDemolisteform(data) {
  if (!erObjekt(data) || Object.keys(data).join(",") !== "testkombinasjoner") {
    return false;
  }
  const liste = data.testkombinasjoner;
  return (
    Array.isArray(liste) &&
    liste.every(harTestkombinasjonsform) &&
    liste.map((kombinasjon) => kombinasjon.id).join(",") === DEMO_IDER.join(",")
  );
}

export async function hentDemoliste() {
  const svar = await kall("/api/demo");
  if (svar.ok && !harDemolisteform(svar.data)) {
    return feil("server_utilgjengelig");
  }
  return svar;
}

// Et lagret svar (Story 3.5, AD-20): formen til `Analyseresultat`, med et utkast som ikke er
// blankt, og alle metadatafeltene metadatalinjen viser (beslutningspunkt 5). Kilden må være
// «lagret», og testkombinasjonen må være den som ble bedt om. Ukjent form gir `intern_feil`,
// så linjen aldri viser `undefined` eller `null`, og ingenting byttes ut.
// `antall_nedgradert` må være et heltall ≥ 0 (`erTall`).
const DATO = /^\d{4}-\d{2}-\d{2}$/;

// En faktisk kalenderdato på formen ÅÅÅÅ-MM-DD (P5, steg 4): `2026-13-45` avvises.
function erDato(verdi) {
  if (typeof verdi !== "string" || !DATO.test(verdi)) {
    return false;
  }
  const dato = new Date(`${verdi}T00:00:00Z`);
  return !Number.isNaN(dato.getTime()) && dato.toISOString().slice(0, 10) === verdi;
}

function harLagretform(data, id) {
  if (!harAnalyseform(data) || typeof data.soknadsutkast !== "string") {
    return false;
  }
  const m = data.metadata;
  return (
    erTall(data.antall_nedgradert) &&
    erObjekt(m) &&
    m.kilde === "lagret" &&
    m.testkombinasjon === id &&
    // 1–3 som `Demofil.kjoring` (Story 3.4, P6; NFR-13).
    Number.isInteger(m.kjoring) &&
    m.kjoring >= 1 &&
    m.kjoring <= 3 &&
    erTekst(m.modell) &&
    erTekst(m.promptversjon) &&
    erDato(m.dato)
  );
}

export async function hentLagret(id) {
  if (!DEMO_IDER.includes(id)) {
    return feil("intern_feil");
  }
  const svar = await kall(`/api/demo/${id}`);
  if (svar.ok && !harLagretform(svar.data, id)) {
    return feil("intern_feil");
  }
  return svar;
}
