// Alle faste tekster i grensesnittet (AD-18). Ordlyden følger EXPERIENCE.md ordrett.
// Tekstene for seksjon 3–4, varselboks og demo kommer i senere stories.

// Tall med mellomrom som tusenskille: 15000 → «15 000».
export function formaterTall(tall) {
  return String(tall).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
}

const FELTNAVN = Object.freeze({ cv: "CV-teksten", annonse: "Annonseteksten" });

export const TEKSTER = Object.freeze({
  appnavn: "AI CV-assistent",
  topptekst:
    "Se hvordan CV-en din møter kravene i en stillingsannonse, og få forslag og et søknadsutkast basert på det som faktisk står i CV-en.",
  seksjon1: "Lim inn tekst",
  cvEtikett: "CV-tekst",
  annonseEtikett: "Annonsetekst",
  cvPlassholder: "Lim inn teksten fra CV-en din her.",
  annonsePlassholder:
    "Lim inn teksten fra stillingsannonsen her. Den kan være på norsk eller engelsk.",
  personvernTittel: "Før du analyserer:",
  personvernTekst:
    "CV-teksten og annonseteksten sendes til en ekstern AI-tjeneste for å lage analysen. Fjern unødvendige personopplysninger, som telefonnummer, e-postadresse og adresse, før du limer inn. Appen lagrer ikke teksten – alt forsvinner når du lukker eller laster inn siden på nytt.",
  bekreftelse: "Jeg har lest informasjonen",
  analyser: "Analyser",
  analyserPaaNytt: "Analyser på nytt",
  analyserHjelp: "Lim inn begge tekstene og bekreft informasjonen for å starte analysen.",
  kravanalyse: "Kravanalyse",
  // Statusmerkene (DESIGN.md): ikon og tekst.
  status: Object.freeze({
    dekket: "✓ Dekket",
    ikke_oppgitt: "? Ikke oppgitt",
    mangler: "✕ Mangler",
  }),
  // Fast statusforklaring (UX-DR10). «Dekket» avviker bevisst fra EXPERIENCE.md
  // (spec 1.5): den skiller KI-ens vurdering fra den tekniske kildekontrollen.
  statusforklaring: Object.freeze({
    dekket: "KI-en vurderer kravet som oppfylt, og kildehenvisningen er bekreftet i CV-teksten.",
    ikke_oppgitt:
      "CV-teksten sier ingenting som avgjør om kravet er oppfylt – har du kompetansen, kan du legge den til og analysere på nytt",
    mangler: "CV-teksten viser at kravet ikke er oppfylt",
  }),
  kravgrupper: Object.freeze({
    skal_krav: "Skal-krav",
    onsket_kvalifikasjon: "Ønskede kvalifikasjoner",
  }),
  tomGruppe: Object.freeze({
    skal_krav: "Stillingsannonsen har ingen skal-krav.",
    onsket_kvalifikasjon: "Stillingsannonsen har ingen ønskede kvalifikasjoner.",
  }),
  ingenKrav:
    "Fant ingen annonsekrav i annonseteksten. Kontroller at du har limt inn hele stillingsannonsen.",
  kolonner: Object.freeze(["Annonsekrav", "Status", "Kildehenvisning fra CV-en"]),
  ingenKilde: "–",
  analyserer: "Analyserer …",
  lasterAnalyse: "Analyserer CV-teksten mot stillingsannonsen. Dette kan ta opptil ett minutt.",
  analyseFerdig: "Analysen er ferdig.",
  analyseOppdatert: "Analysen er oppdatert. Søknadsutkastet ditt er beholdt.",
  ubekreftetKilde:
    "⚠ Kildehenvisningen kunne ikke bekreftes i CV-teksten, så kravet vises ikke som dekket.",
  teller: (antall, maks) => `${formaterTall(antall)} / ${formaterTall(maks)} tegn`,
  forKort: (felt, grense, lengde) =>
    `${FELTNAVN[felt]} er for kort til å analysere. Den må ha minst ${formaterTall(grense)} tegn (nå ${formaterTall(lengde)}). Ingenting er sendt.`,
  forLang: (felt, grense, lengde) =>
    `${FELTNAVN[felt]} er for lang. Kort den ned med ${formaterTall(lengde - grense)} tegn (maks ${formaterTall(grense)}). Ingenting er sendt.`,
});
