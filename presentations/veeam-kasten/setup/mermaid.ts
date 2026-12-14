/* Mermaid im Hausstil: neutrale Flächen, Kasten-Grün als Linien-/Rahmenfarbe. */
import { defineMermaidSetup } from '@slidev/types'

export default defineMermaidSetup(() => ({
  theme: 'base',
  themeVariables: {
    fontFamily: 'Inter, system-ui, sans-serif',
    fontSize: '18px',
    primaryColor: '#e8f3ec',
    primaryBorderColor: '#00813a',
    primaryTextColor: '#111322',
    lineColor: '#5b6b66',
    edgeLabelBackground: '#f7f6f3',
  },
}))
