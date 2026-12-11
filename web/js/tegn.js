// Tegntelling og lengdekontroll (AD-14). Speiler `app/core/inputkontroll.py`.
// Lengde = antall Unicode-kodepunkter etter trimming med det eksplisitte settet.
// Innebygd `trim()` brukes ikke: den fjerner andre tegn enn settet.
// Serveren er autoritativ; denne kontrollen stopper bare kall som uansett ville blitt avvist.

export const TRIMMINGSSETT = Object.freeze([
  0x0009, 0x000a, 0x000b, 0x000c, 0x000d, 0x0020, 0x00a0, 0x1680,
  0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007, 0x2008, 0x2009, 0x200a,
  0x2028, 0x2029, 0x202f, 0x205f, 0x3000, 0xfeff,
]);

const SETT = new Set(TRIMMINGSSETT);

function trimmedeKodepunkter(tekst) {
  const tegn = Array.from(tekst);
  let start = 0;
  let slutt = tegn.length;
  while (start < slutt && SETT.has(tegn[start].codePointAt(0))) {
    start += 1;
  }
  while (slutt > start && SETT.has(tegn[slutt - 1].codePointAt(0))) {
    slutt -= 1;
  }
  return tegn.slice(start, slutt);
}

export function trim(tekst) {
  return trimmedeKodepunkter(tekst).join("");
}

export function lengde(tekst) {
  return trimmedeKodepunkter(tekst).length;
}

function kontrollerFelt(felt, tekst, minimum, maks) {
  const n = lengde(tekst);
  if (n < minimum) {
    return { type: "for_kort", felt, grense: minimum, lengde: n };
  }
  if (n > maks) {
    return { type: "for_lang", felt, grense: maks, lengde: n };
  }
  return null;
}

// Lengdefeil i AD-10-formatet for begge felt, CV-teksten først. Tom liste betyr gyldig.
export function kontroller(cv, annonse, grenser) {
  return [
    kontrollerFelt("cv", cv, grenser.cv_min, grenser.maks),
    kontrollerFelt("annonse", annonse, grenser.annonse_min, grenser.maks),
  ].filter((feil) => feil !== null);
}
