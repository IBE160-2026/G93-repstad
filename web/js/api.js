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

async function kall(sti, init = {}) {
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
    if (data !== null && typeof data === "object" && Array.isArray(data.feil)) {
      return { ok: false, feil: data.feil };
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

// Et vellykket svar med ukjent form behandles som `server_utilgjengelig` (AD-10).
// Tåler alle JSON-verdier (null, tall, tekst, lister) uten å kaste unntak.
function harAnalyseform(data) {
  return (
    data !== null &&
    typeof data === "object" &&
    !Array.isArray(data) &&
    Array.isArray(data.krav) &&
    Array.isArray(data.forslag) &&
    Object.hasOwn(data, "soknadsutkast")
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
