// Seksjon 2: kravanalysen (Story 1.5, UX-DR10–12). Fast statusforklaring og to ekte
// tabeller gruppert etter kravtype, med kravene i svarets rekkefølge innenfor gruppen.
// Ett statusmerke per krav. Dekkede krav viser sitatet ordrett i «» og kursiv; ellers
// «–», eller den faste advarselen når kildehenvisningen ikke kunne bekreftes (FR-6).
// En ubekreftet kildehenvisning er `null` i tilstanden og kan ikke vises her.
// Ingen poengsum, opptelling, sortering eller filtrering. Ingen oversettelse (FR-7).
// Tekst settes alltid med `textContent` (AD-18).

import { TEKSTER } from "../tekster.js";

const STATUSER = ["dekket", "ikke_oppgitt", "mangler"];
const GRUPPER = ["skal_krav", "onsket_kvalifikasjon"];

function lag(tag, klasse, tekst) {
  const element = document.createElement(tag);
  if (klasse) {
    element.className = klasse;
  }
  if (tekst !== undefined) {
    element.textContent = tekst;
  }
  return element;
}

function merke(status) {
  return lag("span", `status-badge status-${status}`, TEKSTER.status[status] ?? "");
}

function tegnStatusforklaring(liste) {
  liste.replaceChildren(
    ...STATUSER.map((status) => {
      const punkt = lag("li");
      punkt.append(merke(status), " ", lag("span", "", TEKSTER.statusforklaring[status]));
      return punkt;
    }),
  );
}

function kildecelle(krav) {
  const celle = lag("td", "kilde");
  if (krav.kildehenvisning_ubekreftet) {
    celle.append(lag("span", "kilde-advarsel", TEKSTER.ubekreftetKilde));
  } else if (krav.status === "dekket" && krav.kildehenvisning !== null) {
    // Ordrett i «» og kursiv (UX-DR12); anførselstegnene er en del av teksten.
    celle.append(lag("span", "sitat", `«${krav.kildehenvisning}»`));
  } else {
    celle.textContent = TEKSTER.ingenKilde;
  }
  return celle;
}

function tegnTabell(gruppe, krav) {
  const overskriftId = `kravgruppe-${gruppe}`;
  const del = lag("section", "kravgruppe");
  del.setAttribute("aria-labelledby", overskriftId);
  const overskrift = lag("h3", "group-title", TEKSTER.kravgrupper[gruppe]);
  overskrift.id = overskriftId;
  del.append(overskrift);
  if (krav.length === 0) {
    del.append(lag("p", "tom-tekst", TEKSTER.tomGruppe[gruppe]));
    return del;
  }
  const tabell = lag("table", "kravtabell");
  tabell.setAttribute("aria-labelledby", overskriftId);
  const hode = lag("thead");
  const hodeRad = lag("tr");
  for (const tekst of TEKSTER.kolonner) {
    const th = lag("th", "", tekst);
    th.scope = "col";
    hodeRad.append(th);
  }
  hode.append(hodeRad);
  const kropp = lag("tbody");
  for (const k of krav) {
    const rad = lag("tr");
    const status = lag("td", "status");
    status.append(merke(k.status));
    rad.append(lag("td", "kravtekst", k.tekst), status, kildecelle(k));
    kropp.append(rad);
  }
  tabell.append(hode, kropp);
  del.append(tabell);
  return del;
}

// Metadatalinjen i demomodus (M1, FR-15, EXPERIENCE.md): bare for et lagret svar, og den
// starter alltid med den faste teksten `TEKSTER.metadataLagret`. Verdiene er validert i `api.js`.
function tegnMetadata(tilstand, element) {
  const metadata = tilstand.analyse?.metadata;
  const vis = tilstand.modus === "demo" && metadata?.kilde === "lagret";
  element.hidden = !vis;
  if (!vis) {
    element.replaceChildren();
    return;
  }
  const [fet, resten] = TEKSTER.metadataLagret(metadata);
  element.replaceChildren(lag("strong", null, fet), document.createTextNode(` ${resten}`));
}

export function tegnKravanalyse(tilstand, el) {
  tegnMetadata(tilstand, el.metadata);
  if (tilstand.analyse === null) {
    el.seksjon.hidden = true;
    el.grupper.replaceChildren();
    return;
  }
  tegnStatusforklaring(el.forklaring);
  const alle = tilstand.analyse.krav;
  if (alle.length === 0) {
    el.grupper.replaceChildren(lag("p", "tom-tekst ingen-krav", TEKSTER.ingenKrav));
  } else {
    // `filter` bevarer svarets rekkefølge innenfor hver gruppe.
    el.grupper.replaceChildren(
      ...GRUPPER.map((gruppe) =>
        tegnTabell(
          gruppe,
          alle.filter((k) => k.kravtype === gruppe),
        ),
      ),
    );
  }
  el.seksjon.hidden = false;
}
