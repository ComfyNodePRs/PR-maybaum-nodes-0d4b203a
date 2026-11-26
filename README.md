# Maybaum Custom Nodes

ComfyUI-Nodes für Text-, Bild- und Videogenerierung über OpenRouter und fal, dazu Upscaling, Inpainting und Frame-Interpolation über fal.

Die Nodes nutzen kostenpflichtige Cloud-Dienste. Es braucht ein eigenes Konto mit API-Key bei OpenRouter, fal oder beiden.

## Installation

Im ComfyUI-Manager nach «Maybaum Nodes» suchen und installieren, oder:

```bash
comfy node install maybaum-nodes
```

Oder manuell:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/maybaum-ag/maybaum-nodes.git
```

ComfyUI neu starten. Die Nodes erscheinen in der Kategorie «Maybaum». Getestet mit ComfyUI v0.42.5.

## API-Keys

1. Key erstellen bei [OpenRouter](https://openrouter.ai/settings/keys) oder [fal](https://fal.ai/dashboard/keys).
2. Node «OpenRouter API Key» oder «fal API Key» einfügen, «Manage keys» klicken.
3. Alias wählen (z. B. `projekt-a`), Key einfügen, «Verify and save».
4. Ausgang «API Key» an die Nodes desselben Anbieters anschliessen.

Keys bleiben nur im Arbeitsspeicher und müssen nach jedem Neustart neu eingefügt werden. Im Workflow steht nur der Alias. Keys nie in ein Textfeld einer Node schreiben.

## Nodes

Alle Nodes laden ihre Modellliste live vom Anbieter. Jede Node zeigt nur die Optionen, die das gewählte Modell unterstützt, «auto» bedeutet: Standard des Modells. Bildeingänge, die das Modell nicht nutzt, heissen «(not used)», nötige «(required)». Passt ein verbundener Eingang nicht zum Modell, bricht ComfyUI vor dem Start ab, bevor Kosten entstehen.

Oben rechts auf der Node stehen die geschätzten Kosten für die aktuellen Einstellungen und nach einem Run dessen Kosten («last run»). Bei OpenRouter sind das die abgerechneten Kosten, bei fal Einheitspreis mal Menge, da fal keine Kosten pro Run meldet. fal-Preise erscheinen erst, wenn ein fal-Key geladen ist. Der Ausgang `info` enthält Alias, Modell, Dauer und Kosten des Runs.

### OpenRouter API Key, fal API Key

Wählen den Alias eines geladenen Keys. «Manage keys» fügt Keys hinzu, prüft sie beim Anbieter und entfernt sie. Der Ausgang passt nur an Nodes desselben Anbieters.

### OpenRouter LLM

Textgenerierung mit den Sprachmodellen von OpenRouter, z. B. Claude, GPT, Gemini, Llama, DeepSeek. Etwa für Prompts, Bildbeschreibungen oder Übersetzungen.

- **Eingänge:** Prompt, System-Prompt, Bilder (beliebig viele, jedes auch als Batch), Video.
- **Optionen je nach Modell:** Reasoning-Aufwand, Temperatur, maximale Tokens, Seed, JSON-Ausgabe.
- **Ausgänge:** Text, `info` mit Tokens.

Die Kosten oben rechts sind der Preis pro Million Tokens für Eingabe und Antwort, da die Länge der Antwort vorher unbekannt ist.

### OpenRouter Image

Bildgenerierung über die Bild-Modelle von OpenRouter.

- **Eingänge:** Prompt, Referenzbilder (beliebig viele, jedes auch als Batch).
- **Optionen je nach Modell:** Seitenverhältnis, Auflösung, Qualität, Ausgabeformat, Seed, transparenter Hintergrund, Anzahl Bilder.
- **Ausgänge:** Bild, `info`, Maske der Transparenz.

### OpenRouter Video

Videogenerierung über die Video-Modelle von OpenRouter.

- **Eingänge:** Prompt, Start- und Endbild, Referenzbilder, Referenzvideo.
- **Optionen je nach Modell:** Dauer, Auflösung, Seitenverhältnis, Audio, Seed.
- **Ausgänge:** Video, `info`.

Manche Modelle laufen bei OpenRouter nur mit einem eigenen Key des Modellanbieters (BYOK). Die Node meldet das beim Run.

### fal Image

Bildgenerierung und -bearbeitung über fal: Text-to-Image- und Edit-Modelle, z. B. Flux, Nano Banana, Seedream, Kontext.

- **Eingänge:** Prompt, Referenzbilder für Edit-Modelle.
- **Optionen je nach Modell:** Negativ-Prompt, Seitenverhältnis, Bildgrösse, Auflösung, Anzahl Bilder, Seed.
- **Ausgänge:** Bild, `info`, Maske der Transparenz.

### fal Video

Videogenerierung über fal: Text-to-Video- und Image-to-Video-Modelle, z. B. Kling, Veo, MiniMax, Wan.

- **Eingänge:** Prompt, Start- und Endbild, Referenzbilder.
- **Optionen je nach Modell:** Negativ-Prompt, Dauer, Seitenverhältnis, Auflösung, Audio, Seed.
- **Ausgänge:** Video, `info`.

### fal Image Upscale

Vergrössert Bilder. Jedes Bild eines Batches läuft einzeln.

- **Optionen je nach Modell:** Faktor, Modellvariante, Zielauflösung, Kreativität, Prompt.
- **Ausgänge:** Bild, `info`, Maske der Transparenz.

### fal Image Inpaint

Malt den maskierten Bereich neu. Maske im Masken-Editor von «Load Image» malen, weiss = neu malen.

- **Eingänge:** Bild, Maske, optional ein Referenzbild für Modelle wie Flux Kontext Inpaint.
- **Optionen je nach Modell:** Prompt, Negativ-Prompt, Stärke, Seed. `keep_unmasked` setzt das Ergebnis nur im maskierten Bereich ein, der Rest bleibt pixelgenau.
- **Ausgänge:** Bild, `info`.

### fal Video Upscale

Vergrössert Videos.

- **Optionen je nach Modell:** Faktor, Modellvariante, Zielauflösung, Kreativität, Prompt, Ziel-Bildrate.
- **Ausgänge:** Video, `info`.

### fal Video Interpolate

Erzeugt Zwischenbilder für eine höhere Bildrate oder Slow-Motion.

- **Optionen je nach Modell:** Modellvariante, Ziel-Bildrate, Zwischenbilder pro Bildpaar, Verlangsamung.
- **Ausgänge:** Video, `info`.

## Datenschutz

Eingaben gehen an OpenRouter, fal und die jeweiligen Modellanbieter. Vertrauliche oder personenbezogene Inhalte nur verarbeiten, wenn das zulässig ist.

## Lizenz

GPL-3.0, wie ComfyUI. Siehe [LICENSE](LICENSE).
