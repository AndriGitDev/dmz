// Turns the brand pack's on-dark by-line (assets/garmur/, copied verbatim) into inline SVG whose
// ink follows currentColor, so it reads in the light and dark side panel themes. Only fill colours
// change; path data is untouched. The preposition is drawn at 62 percent of the ink, as the pack
// specifies, and the cut corner uses --garmur-accent (defined once in the side panel stylesheet).
import fraGarmi from '../assets/garmur/fra-garmi-on-dark.svg?raw';

export function garmurBylineIs(): string {
  const out = fraGarmi
    .replace(/<title>[^<]*<\/title>\s*/, '')
    .replace(/\s(?:width|height|role|aria-label)="[^"]*"/g, '')
    .replace('<svg ', '<svg class="garmur-byline" aria-hidden="true" focusable="false" ')
    .replaceAll('fill="#A39F97"', 'fill="currentColor" fill-opacity="0.62"')
    .replaceAll('fill="#F4F2EE"', 'fill="currentColor"')
    .replaceAll('fill="#FF4D00"', 'fill="var(--garmur-accent, #FF4D00)"');
  if (/fill="#/i.test(out)) throw new Error('Unexpected colour in Garmur by-line artwork.');
  return out.trim();
}
