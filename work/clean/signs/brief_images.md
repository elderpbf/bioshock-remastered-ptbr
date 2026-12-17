# Read BioShock poster images and complete the game's poster captions (PT-BR)

Working folder (absolute): C:/Users/Elder/AppData/Local/Temp/claude/s/064333925570/scratchpad/wiki

In BioShock (2007), looking at a poster shows a one-line caption. The captions are 2K's short labels,
so a Portuguese reader misses the rest of the poster. You get a slice of poster images downloaded from
the English BioShock Wiki. Read each image (Read tool on the PNG) and, where it is the in-game texture
behind one of the captions, write a fuller Portuguese caption.

Inputs:
- slice_N.tsv: your images, one per line: image path (relative to the working folder) TAB wiki File page URL.
- cands2.tsv: every caption that can be completed: sid TAB texture name in the game TAB current Portuguese label.
- C:/Users/Elder/Google Drive Streaming/My Drive/Archive/Tech/Dev/Personal/Lean-Projects/Game-Translation/BioShock-Remastered/clean/terms.tsv:
  binding glossary English TAB Portuguese (brands, places, plasmids, tonics). Read it first.

Matching gate, strict. Accept a pair (image, sid) only if BOTH hold:
1. The text the current label translates is printed, in English, on the image (e.g. label "Vitastat:
   frequentemente copiado, nunca igualado" needs "Often copied, never equaled" on it; label "Cerveja 123"
   needs "123 Beer" as the poster's brand). A same-brand poster with other text does not pass.
2. The image is a BioShock 1 (Rapture, 1960) poster, sign or ad, not BioShock 2, Infinite, Burial at Sea, fan art or a real-world photo.
When unsure, skip. A wrong caption is worse than a short one. An image can match more than one sid
(the game sometimes has two textures of the same poster); list each.

Caption rules:
- Transcribe the poster's English text (headline, slogan, main body lines; skip fine print and prices
  unless they are the point). Then translate into natural Brazilian Portuguese as ONE line:
  brand or headline, then ": ", then the rest. At most about 130 characters. 1950s ad tone for ads.
- Keep the current label's wording where it already says the same thing; extend it, don't reword it.
- Wrap it in double quotes exactly like the current label ("..."). No line breaks, no \n.
- Terms in terms.tsv are binding. Fully accented PT-BR, sentence case (not Title Case).
- Never invent text you cannot read. Illegible parts are left out.
- Read only the images and the three input files. Do not open any other file of the project, nor any
  Portuguese website or translation of BioShock. Do not browse the web.

Output: res_N.jsonl in the working folder, one JSON object per accepted pair:
{"sid": 5183, "image": "png/....png", "page": "<File page URL>", "label_seen": "<the English words on the image that the current label translates>", "en_text": "<your transcription>", "pt": "\"...\""}
Write it with the Write tool or Python (UTF-8, ensure_ascii=False). Check it parses.
Reply with: number of images read, number of pairs accepted, and any image you think matches a caption but failed the gate (sid + why), in at most 15 lines.
