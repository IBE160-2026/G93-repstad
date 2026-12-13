// Listen over testkombinasjoner i demomodus (Story 3.3, FR-14, UX-DR23, DESIGN.md
// test-option). Native radioknapper i én gruppe, så klikk, mellomrom og piltaster virker
// uten egen tastaturkode. Titler og beskrivelser kommer fra API-et (AD-17), og all tekst
// settes med `textContent`.

import { TEKSTER } from "../tekster.js";

// Hva listen sist ble bygget fra. Radioknappene bygges bare på nytt når innholdet endres,
// så fokus og valg ikke går tapt ved hver tegning.
let byggetFra = null;

function nokkel(liste) {
  return JSON.stringify(
    liste.map((k) => [k.id, k.tittel, k.beskrivelse, k.sprakscenario, k.tilgjengelig]),
  );
}

function lagAlternativ(kombinasjon) {
  const id = kombinasjon.id;
  const etikett = document.createElement("label");
  etikett.className = "test-option";
  etikett.dataset.id = id;

  const radio = document.createElement("input");
  radio.type = "radio";
  radio.name = "testkombinasjon";
  radio.value = id;
  radio.id = `testkombinasjon-${id}`;

  const tekst = document.createElement("span");
  tekst.className = "test-option-tekst";
  const tittel = document.createElement("strong");
  tittel.className = "test-option-tittel";
  tittel.id = `testkombinasjon-${id}-tittel`;
  tittel.textContent = `${id} – ${kombinasjon.tittel}`;
  const beskrivelse = document.createElement("span");
  beskrivelse.id = `testkombinasjon-${id}-beskrivelse`;
  beskrivelse.textContent = kombinasjon.beskrivelse;
  tekst.append(tittel, beskrivelse);
  const beskrevetAv = [beskrivelse.id];
  if (!kombinasjon.tilgjengelig) {
    const status = document.createElement("span");
    status.className = "test-option-status";
    status.id = `testkombinasjon-${id}-status`;
    status.textContent = TEKSTER.ikkeTilgjengelig;
    tekst.append(status);
    beskrevetAv.push(status.id);
  }
  // Navnet er tittelen; beskrivelsen og «Ikke tilgjengelig» leses som beskrivelse.
  radio.setAttribute("aria-labelledby", tittel.id);
  radio.setAttribute("aria-describedby", beskrevetAv.join(" "));

  etikett.append(radio, tekst);
  return etikett;
}

export function tegnDemoliste(tilstand, el) {
  const liste = tilstand.demo.liste;
  const vis = tilstand.modus === "demo" && liste.length > 0;
  el.liste.hidden = !vis;
  if (!vis) {
    return;
  }
  const ny = nokkel(liste);
  if (ny !== byggetFra) {
    el.rutenett.replaceChildren(...liste.map(lagAlternativ));
    byggetFra = ny;
  }
  for (const etikett of el.rutenett.children) {
    const valgt = etikett.dataset.id === tilstand.demo.valgt;
    const radio = etikett.querySelector("input");
    radio.checked = valgt;
    // Låst også mens et lagret svar hentes (Story 3.5, første beskyttelse mot utdaterte svar).
    radio.disabled = tilstand.pagaende !== null || tilstand.demo.henter !== null;
    etikett.classList.toggle("test-option-selected", valgt);
  }
}
