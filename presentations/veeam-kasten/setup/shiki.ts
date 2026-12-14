/* Code-Blöcke liegen auf dunkler Fläche (--bg-deep) → immer ein dunkles Shiki-Theme. */
import { defineShikiSetup } from '@slidev/types'

export default defineShikiSetup(() => ({
  themes: {
    dark: 'vitesse-dark',
    light: 'vitesse-dark',
  },
}))
