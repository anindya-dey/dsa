import type { MermaidConfig } from "mermaid";

// Mermaid measures labels before emitting SVG. The canvas font used for
// measurement must be the same explicit font that the SVG will render.
export async function initializeMermaid(
  mermaid: { initialize: (config: MermaidConfig) => void },
  fonts: Pick<FontFaceSet, "ready">,
  getFontFamily: () => string,
) {
  await fonts.ready;
  mermaid.initialize({
    startOnLoad: false,
    securityLevel: "strict",
    theme: "neutral",
    fontFamily: getFontFamily(),
  });
}
