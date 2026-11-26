# Maybaum Custom Nodes

ComfyUI-Nodes für Bild- und Videogenerierung über OpenRouter sowie Upscaling und Frame-Interpolation über fal.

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

- **OpenRouter API Key**, **fal API Key** · Wählen den Alias.
- **OpenRouter Image** · Bildgenerierung, optional mit Referenzbildern.
- **OpenRouter Video** · Videogenerierung, optional mit Start-, Endbild und Referenzen.
- **fal Image** · Bildgenerierung und -bearbeitung, optional mit Referenzbildern.
- **fal Video** · Videogenerierung, optional mit Start-, Endbild und Referenzen.
- **fal Image Upscale** · Vergrössert Bilder.
- **fal Image Inpaint** · Malt den maskierten Bereich neu. Maske im Masken-Editor von «Load Image» malen, weiss = neu malen.
- **fal Video Upscale** · Vergrössert Videos.
- **fal Video Interpolate** · Höhere Bildrate oder Slow-Motion.

Jede Node zeigt nur die Optionen, die das gewählte Modell unterstützt. Bildeingänge, die das Modell nicht nutzt, heissen «(not used)», nötige «(required)». Passt ein verbundener Eingang nicht zum Modell, bricht ComfyUI vor dem Start ab, bevor Kosten entstehen. «auto» bedeutet: Standard des Modells. Oben rechts stehen die geschätzten Kosten, der Ausgang `info` zeigt die Details zum Run.

## Datenschutz

Eingaben gehen an OpenRouter, fal und die jeweiligen Modellanbieter. Vertrauliche oder personenbezogene Inhalte nur verarbeiten, wenn das zulässig ist.

## Lizenz

GPL-3.0, wie ComfyUI. Siehe [LICENSE](LICENSE).
