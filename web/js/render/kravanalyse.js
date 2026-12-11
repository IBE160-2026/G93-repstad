// Seksjon 2: kravanalysen. Story 1.2 viser bare kravtekstene som en liste;
// tabeller, statusmerker og sitater kommer i Story 1.5. Tekst settes alltid med
// `textContent` (AD-18).

export function tegnKravanalyse(tilstand, seksjon, liste) {
  if (tilstand.analyse === null) {
    seksjon.hidden = true;
    liste.replaceChildren();
    return;
  }
  const punkter = tilstand.analyse.krav.map((krav) => {
    const punkt = document.createElement("li");
    punkt.textContent = krav.tekst;
    return punkt;
  });
  liste.replaceChildren(...punkter);
  seksjon.hidden = false;
}
