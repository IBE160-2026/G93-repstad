// Seksjon 3: CV-forbedringsforslag (Story 2.1, UX-DR14). Ett kort per forslag i
// modellens rekkefølge; ingen sortering, filtrering eller gruppering (AD-7). Kortene
// kan bare leses. «Knyttet til» viser kravtekstene i `krav_ider`-rekkefølge, hver
// tekst én gang. Tom liste gir den faste teksten og er ikke en feil (FR-8).
// `cv_grunnlag` finnes ikke i tilstanden (AD-20). Tekst settes med `textContent` (AD-18).

import { TEKSTER } from "../tekster.js";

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

function kravtekster(forslag, kravEtterId) {
  const unike = [...new Set(forslag.krav_ider)];
  return unike.map((id) => kravEtterId.get(id) ?? id).join(", ");
}

// Bare egne nøkler: et uventet `type` som «constructor» gir ikke tekst fra prototypen.
function typenavn(type) {
  return Object.hasOwn(TEKSTER.forslagstype, type) ? TEKSTER.forslagstype[type] : "";
}

// Typen står inne i overskriften, foran tittelen, slik at den høres ved navigering
// mellom overskrifter (som i mockupen: type og tittel på samme linje).
function kort(forslag, kravEtterId) {
  const punkt = lag("li", "suggestion-card");
  const tittel = lag("h3", "forslag-korttittel");
  tittel.append(
    lag("span", "kicker", typenavn(forslag.type)),
    " ",
    lag("span", "forslag-korttekst", forslag.forslag),
  );
  punkt.append(
    tittel,
    lag("p", "forslag-begrunnelse", forslag.begrunnelse),
    lag("p", "knyttet-til", `${TEKSTER.knyttetTil} ${kravtekster(forslag, kravEtterId)}`),
  );
  return punkt;
}

export function tegnForslag(tilstand, el) {
  if (tilstand.analyse === null) {
    el.seksjon.hidden = true;
    el.liste.replaceChildren();
    return;
  }
  const { krav, forslag } = tilstand.analyse;
  if (forslag.length === 0) {
    el.liste.replaceChildren(lag("p", "tom-tekst ingen-forslag", TEKSTER.ingenForslag));
  } else {
    const kravEtterId = new Map(krav.map((k) => [k.id, k.tekst]));
    const liste = lag("ul", "forslagsliste");
    liste.setAttribute("role", "list");
    liste.append(...forslag.map((f) => kort(f, kravEtterId)));
    el.liste.replaceChildren(liste);
  }
  el.seksjon.hidden = false;
}
