// Demobanneret (UX-DR22, FR-13): synlig så lenge appen er i demomodus. Det har ingen
// lukkeknapp, og teksten settes én gang i `main.js` med `textContent`.

export function tegnDemobanner(tilstand, el) {
  el.hidden = tilstand.modus !== "demo";
}
