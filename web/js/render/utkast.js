// Seksjon 4: søknadsutkastet (Story 2.2, UX-DR15, UX-DR17, UX-DR28). Feltet viser
// `utkast.tekst` og er skrivebeskyttet mens et KI-kall pågår; redigering går bare
// gjennom `redigerUtkast` i `state.js`. Kopiering bruker teksten slik den står i
// tilstanden nå, også med endringene, og virker også under et kall.
//
// Tilbakemeldingen etter kopiering («Kopiert ✓» i 2 s, eller feilmeldingen) er
// flyktig visning og ligger her, ikke i AD-18-tilstanden (beslutningspunkt 1).
// En ny kopiering, en feil og et nytt utkast nullstiller tidtakeren. Svar fra en
// kopiering som ble startet før et nytt utkast eller en senere kopiering, ignoreres.

import { kanGenerere, statusmelding, tekstEndretEtterAnalyse } from "../state.js";
import { TEKSTER } from "../tekster.js";
import { settBekreftelseshjelp } from "./varsel.js";

export const KOPIERT_MS = 2000;

let melding = null; // null | "kopiert" | "feil"
let tidtaker = null;
let forsok = 0; // øker ved hver kopiering og ved nytt utkast
let sistGenerert = null;

function stoppTidtaker() {
  if (tidtaker !== null) {
    clearTimeout(tidtaker);
    tidtaker = null;
  }
}

// Tekst skrives bare når den endres: ellers byttes tekstnoden i `aria-live`-feltet ved
// hver omtegning (hvert tastetrykk), og skjermlesere kan lese meldingen opp igjen (R4).
function settTekst(element, tekst) {
  if (element.textContent !== tekst) {
    element.textContent = tekst;
  }
}

function tegnKopistatus(el) {
  const kopiert = melding === "kopiert";
  settTekst(el.kopier, kopiert ? TEKSTER.kopiert : TEKSTER.kopier);
  // DESIGN.md: `button-primary` → `button-copied` i 2 s (R3).
  el.kopier.classList.toggle("knapp-kopiert", kopiert);
  settTekst(
    el.status,
    kopiert ? TEKSTER.kopiert : melding === "feil" ? TEKSTER.kopieringFeilet : "",
  );
  el.status.classList.toggle("bare-skjermleser", kopiert);
}

// Kalles også av `main.js` etter et vellykket nytt utkast (Story 2.5, punkt 5), så
// kopistatusen nullstilles og sene kopisvar ignoreres også når teksten er lik.
export function nullstillKopistatus(el) {
  stoppTidtaker();
  forsok += 1;
  melding = null;
  tegnKopistatus(el);
}

export async function kopierUtkast(el, tekst) {
  if (typeof tekst !== "string") {
    return;
  }
  stoppTidtaker();
  forsok += 1;
  const mitt = forsok;
  let lyktes = false;
  try {
    await navigator.clipboard.writeText(tekst);
    lyktes = true;
  } catch {
    // Mangler `navigator.clipboard`, kastes en TypeError her; den behandles som feil.
    lyktes = false;
  }
  if (mitt !== forsok) {
    return;
  }
  melding = lyktes ? "kopiert" : "feil";
  // Tømmes først, så samme melding etter en ny kopiering meldes på nytt.
  el.status.textContent = "";
  tegnKopistatus(el);
  if (lyktes) {
    tidtaker = setTimeout(() => {
      tidtaker = null;
      melding = null;
      tegnKopistatus(el);
    }, KOPIERT_MS);
  }
}

// Merket «Basert på forrige analyse» (Story 2.3, UX-DR16, DESIGN.md draft-tag). Feltet
// viser til merket med `aria-describedby`; et skjult element med tekst kunne likevel
// bli lest som beskrivelse, så teksten settes bare når merket vises.
// Merket vises aldri i demomodus (M1).
function tegnMerke(el, vis) {
  settTekst(el.merke, vis ? TEKSTER.basertPaaForrige : "");
  el.merke.hidden = !vis;
}

// «Generer nytt søknadsutkast», statuslinjen og informasjonslinjen (Story 2.5, UX-DR18,
// S4). Statuslinjen i seksjon 4 viser bare lasteteksten og meldingen for nytt utkast
// (A1); seksjon 1 viser bare analysens, så ingenting leses opp to ganger. Knappen
// følger reglene i `kanGenerere`; informasjonslinjen deaktiverer den ikke.
function tegnGenerering(tilstand, el) {
  const genererer = tilstand.pagaende === "utkast";
  settTekst(el.generer, genererer ? TEKSTER.genererer : TEKSTER.generer);
  el.spinner.hidden = !genererer;
  const melding = genererer
    ? TEKSTER.lasterUtkast
    : statusmelding(tilstand) === "nytt_utkast"
      ? TEKSTER.nyttUtkastLaget
      : "";
  settTekst(el.statuslinje, melding);
  el.generer.disabled = !kanGenerere(tilstand);
  const info = tekstEndretEtterAnalyse(tilstand);
  settTekst(el.info, info ? TEKSTER.utkastInfo : "");
  el.info.hidden = !info;
  settBekreftelseshjelp(el.generer, tilstand);
  // Demomodus (M1): knappen er deaktivert med forklaringen ved siden av (FR-15).
  const demo = tilstand.modus === "demo";
  el.demoHjelp.hidden = !demo;
  if (demo) {
    el.generer.setAttribute("aria-describedby", el.demoHjelp.id);
  }
}

export function tegnUtkast(tilstand, el) {
  const utkast = tilstand.utkast;
  if (utkast === null) {
    tegnMerke(el, false);
    if (sistGenerert !== null) {
      sistGenerert = null;
      nullstillKopistatus(el);
    }
    el.seksjon.hidden = true;
    el.felt.value = "";
    return;
  }
  if (utkast.generert_tekst !== sistGenerert) {
    sistGenerert = utkast.generert_tekst;
    nullstillKopistatus(el);
  }
  // Settes bare ved avvik, så markøren ikke flytter seg mens brukeren skriver.
  if (el.felt.value !== utkast.tekst) {
    el.felt.value = utkast.tekst;
  }
  // Også låst mens et lagret svar hentes (Story 3.5).
  el.felt.readOnly = tilstand.pagaende !== null || tilstand.demo.henter !== null;
  tegnMerke(el, utkast.basert_paa_forrige_analyse && tilstand.modus !== "demo");
  tegnGenerering(tilstand, el);
  tegnKopistatus(el);
  el.seksjon.hidden = false;
}
