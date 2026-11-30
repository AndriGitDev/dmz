// The single source of truth for who publishes dmz. Used by the manifest description and the
// side panel by-line. The drawn by-line artwork is assets/garmur/, copied from the brand pack.
export const PUBLISHER = {
  name: 'Garmur',
  url: 'https://garmur.is',
  /** Visible by-line text; also the by-line link's accessible name. */
  byline: { is: 'frá Garmi', en: 'by Garmur' },
} as const;
