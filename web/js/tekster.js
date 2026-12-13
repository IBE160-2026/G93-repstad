// Alle faste tekster i grensesnittet (AD-18). Ordlyden følger EXPERIENCE.md ordrett.
// Demotekstene følger EXPERIENCE.md ordrett (Story 3.2). Tekst om testkombinasjonene står
// aldri her (AD-17).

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
  // Demomodus (UX-DR22, UX-DR24). «Demomodus» står i fet skrift i banneret.
  demobannerUthevet: "Demomodus",
  demobanner:
    " – du ser lagrede svar for fiktive eksempler. Ingenting sendes til en AI-tjeneste. Vil du analysere egen tekst, trenger du vanlig modus med API-nøkkel (se README).",
  seksjon1Demo: "Velg testkombinasjon",
  // Ikonet står i et eget element med `aria-hidden`, så skjermlesere ikke leser det opp (P7).
  laastIkon: "🔒",
  laastForklaring:
    "Feltene er låst i demomodus. Demomodus viser bare de forhåndsdefinerte testkombinasjonene. Slik analyserer du egen tekst: se «Vanlig modus» i README.",
  visAnalyse: "Vis analyse",
  kreverVanligModus: "Krever vanlig modus med API-nøkkel.",
  // Listen over testkombinasjoner (Story 3.3, EXPERIENCE.md). Titler og beskrivelser står
  // bare i `testkombinasjoner.json` (AD-17), aldri her.
  ikkeTilgjengelig: "Ikke tilgjengelig",
  // [fet første setning, resten]
  ingenLagretSvar: (id) => [
    `Det finnes ikke noe gyldig lagret svar for ${id}.`,
    "Evalueringen ga ikke et gyldig og fullstendig svar for denne testkombinasjonen. Se resultattabellen i repoet.",
  ],
  // Feilmeldinger i demomodus (Story 3.5, EXPERIENCE.md): [fet del, resten]. Den fete
  // delen i «kan ikke vises» slutter uten punktum, slik EXPERIENCE.md har den.
  lagretUgyldig: (id) => [
    `Det lagrede svaret for ${id} kan ikke vises`,
    "fordi fila ikke bestod kontrollen. Velg en annen testkombinasjon, eller hent filene på nytt fra repoet (se README).",
  ],
  // Metadatalinjen (EXPERIENCE.md, «Metadata i demo»): [fet del, resten].
  metadataLagret: (m) => [
    "Lagret svar, ikke fasit.",
    `${m.testkombinasjon} · Kjøring ${m.kjoring} · Modell: ${m.modell} · Promptversjon: ${m.promptversjon} · Dato: ${m.dato}`,
  ],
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
  // Seksjon 3 (UX-DR14, EXPERIENCE.md). Typen vises med store bokstaver via CSS.
  forslag: "CV-forbedringsforslag",
  forslagstype: Object.freeze({
    fremhev: "Fremhev",
    omformuler: "Omformuler",
    flytt: "Flytt",
  }),
  knyttetTil: "Knyttet til:",
  // Seksjon 4 (UX-DR15, UX-DR17, EXPERIENCE.md).
  utkast: "Søknadsutkast",
  utkastHjelp: "Du kan redigere teksten direkte. Kontroller alltid innholdet før du bruker det.",
  basertPaaForrige: "Basert på forrige analyse",
  kopier: "Kopier søknadsutkast",
  kopiert: "Kopiert ✓",
  kopieringFeilet: "Kunne ikke kopiere. Marker teksten og kopier den manuelt.",
  // Nytt søknadsutkast (Story 2.5, UX-DR18–20, EXPERIENCE.md).
  generer: "Generer nytt søknadsutkast",
  genererer: "Genererer …",
  lasterUtkast: "Genererer nytt søknadsutkast …",
  nyttUtkastLaget: "Nytt søknadsutkast er laget.",
  utkastInfo:
    "Det nye utkastet bygger på teksten fra siste analyse. Du har endret CV-teksten eller annonseteksten etter det. Kjør «Analyser på nytt» først hvis endringene skal være med.",
  dialogTittel: "Erstatte søknadsutkastet ditt?",
  dialogTekst:
    "Du har endret søknadsutkastet. Et nytt utkast erstatter teksten din, og endringene dine går tapt.",
  behold: "Behold mitt utkast",
  erstatt: "Erstatt",
  // Feil ved nytt utkast: fet første setning, så denne, så andre setning for feiltypen.
  utkastIkkeLaget: "Det nye søknadsutkastet ble ikke laget.",
  utkastBeholdt: "Utkastet ditt er beholdt uendret.",
  ingenForslag:
    "Ingen CV-forbedringsforslag for denne stillingsannonsen. Analysen fant ikke noe i CV-teksten som bør fremheves, omformuleres eller flyttes.",
  analyserer: "Analyserer …",
  lasterAnalyse: "Analyserer CV-teksten mot stillingsannonsen. Dette kan ta opptil ett minutt.",
  // Varselboks ved analysefeil (EXPERIENCE.md, UX-DR20). [fet første setning, resten].
  analysefeil: Object.freeze({
    tidsavbrudd: ["Analysen ble ikke fullført.", "AI-tjenesten svarte ikke innen ett minutt."],
    nettverksfeil: [
      "Analysen ble ikke fullført.",
      "Appen fikk ikke kontakt med AI-tjenesten. Sjekk nettforbindelsen og prøv igjen.",
    ],
    kvote: [
      "Analysen ble ikke fullført.",
      "AI-tjenesten avviste forespørselen fordi en bruks- eller kostnadsgrense er nådd. Prøv igjen senere.",
    ],
    ufullstendig_svar: [
      "Analysen ble ikke fullført.",
      "Svaret fra AI-tjenesten var ufullstendig og kan ikke vises.",
    ],
    tjenestefeil: [
      "Analysen ble ikke fullført.",
      "AI-tjenesten svarte med en feil eller er overbelastet akkurat nå. Vent litt og prøv igjen.",
    ],
    intern_feil: [
      "Analysen ble ikke fullført.",
      "Det oppstod en feil i appen. Kommer feilen tilbake, start appen på nytt slik README beskriver.",
    ],
    server_utilgjengelig: [
      "Analysen ble ikke fullført.",
      "Nettleseren fikk ikke kontakt med appen. Sjekk at appen fortsatt kjører i terminalen, og prøv igjen.",
    ],
  }),
  analyseBeholdt: "Teksten din og eventuelle tidligere resultater er beholdt.",
  // E2 (EXPERIENCE.md): knappene «Gå til demomodus» og «Lukk» (Story 3.6).
  ugyldigNokkel: Object.freeze([
    "AI-tjenesten godtok ikke API-nøkkelen.",
    "Sjekk nøkkelen i .env-fila (se README). Du kan også gå til demomodus og se lagrede svar for fiktive eksempler – teksten du har limt inn og eventuelle resultater blir da ikke tatt med.",
  ]),
  provIgjen: "Prøv igjen",
  // E2 (Story 3.6, EXPERIENCE.md): brukerens eget valg av demomodus.
  gaaTilDemo: "Gå til demomodus",
  lukk: "Lukk",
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
