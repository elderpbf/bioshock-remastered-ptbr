# Complete the captions of BioShock's posters, signs and ads (PT-BR)

When the player looks at a poster or sign, the game shows a one-line caption. 2K's captions are short
labels ("123 Beer"), so players miss the rest of the poster's text. Your job: find the full English text
written on each poster or sign and give a Portuguese caption that carries it.

Input: work/clean/signs/in_NAME.jsonl, one per line {sid, file, object, src, fra, pt}. `object` is the
texture name in the game (a hint: "ad_07_toaster_unlit", "13th_muse_revised", "med_signs_...");
`src`/`fra` are 2K's short Spanish/French label, `pt` is the current Portuguese label.
Output: work/clean/signs/out_NAME.jsonl, one per line {sid, pt, source}, every sid of the input, same order.

Where the English text comes from: the English BioShock Wiki (bioshock.fandom.com), whose pages
transcribe or picture the game's posters, ads and signs (e.g. pages on BioShock advertisements,
posters, the area pages for Medical Pavilion, Neptune's Bounty, Arcadia, Fort Frolic, Hephaestus,
Olympus Heights, Point Prometheus, and the pages of each brand or shop). Use WebSearch and WebFetch.
Clean-room rule, strict: read only English pages. Never open a Portuguese site, a Portuguese
translation of BioShock or any file in this project other than your input, clean/terms.tsv and this brief.

Rules for each caption:
- Found the poster's text: translate it into natural Brazilian Portuguese as one line: the name, then
  ": ", then the slogan or main text, shortened to what a reader takes in at a glance (at most about
  110 characters). Example shape: "Cerveja 123: a cerveja preferida de Rapture!". source = the URL.
- Not found, or the sign is only a name (a door label, a shop name): keep the current `pt`
  unchanged. source = "kept".
- Keep the quotes around the value exactly as in `pt` ("..."). No line breaks, no \n.
- Terms in clean/terms.tsv are binding (brands, places, plasmids, tonics).
- Brazilian Portuguese, fully accented, sentence case; 1950s ad tone for ads.
- Never invent text you did not find: a guess stays "kept".

Check before finishing: every input sid present once, JSON parses, every pt starts and ends with a quote.
Reply with: how many captions you completed, how many kept, and the main URLs you used.
