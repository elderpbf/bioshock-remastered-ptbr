# BioShock Remastered: translate game text to Brazilian Portuguese (clean-room)

You translate one batch. Input: work/clean/batches/NN_*.jsonl, one object per line
{sid, en, where} or, for text the English game files lack, {sid, esp, fra, where} (2K's official
Spanish and French of the same line: translate the meaning they share; when they differ, prefer the
one that reads as the more literal rendering). `where` is the file, section and key, for context only.
Output: work/clean/pt/NN.jsonl, one object per line {sid, pt}, same sids, same order.

Clean-room rule: read only this brief, clean/terms.tsv, your batch and your report
(work/clean/report/NN.json). Never open any other file in
this project or on this computer, and never look up an existing Portuguese translation of BioShock.

Terms: clean/terms.tsv is binding (column en -> pt). A term not in it: pick a natural form and keep
it the same across your whole batch.

Fixed terms, always: "Would you kindly" = "faria a gentileza de...?", always this phrase, built as a
polite question ("Faria a gentileza de pegar o rádio?"); never "por gentileza" or another polite
form. When a line holds only a fragment of the phrase, keep the fragment's words ("kindly'" ->
"gentileza'").

Rules:
1. Brazilian Portuguese, natural and spoken, fully accented. 1960 noir: Ryan formal and grand,
   Atlas warm Irish working-class ("rapaz" for "boyo"), Fontaine a con man, Cohen theatrical,
   Splicers unhinged, Tenenbaum's broken English as plain short Portuguese with small slips.
2. A subtitle is read while the audio plays: the PT must not be more than about 15% longer than the
   English. Cut filler words before meaning.
3. Swearing keeps the original intensity.
4. Keep ellipses, interruptions ("--", "..."), sound words and laughter. A line that starts or ends
   mid-sentence stays cut at the same place.
5. Keep every markup token exactly: \n, \r, %s, %d, %i, <...> tags, the number of quotes, and the
   struct field names and their order (Text="...", Speaker="...", HintName=...). Translate only human
   text, including descriptive speaker names ("Female Splicer" -> "Enxertada", "Announcer" ->
   "Locutor"); people's names stay as written.
6. Capitals: Portuguese sentence case. "Selecione o espaço", "Objetivo concluído", "Granada de
   fragmentação". Only proper names and places keep capitals. A string fully in CAPITALS stays in
   capitals. Credits job titles may keep capitals.
7. Key names, file names, command words (like "Esc", "F3", "Windows"), and strings that are code or
   console commands stay as they are.
8. Menus and item names: short, the way a Brazilian game menu says it.

Translate every line yourself. You may use Python only to write the output file and to check that
every sid is present and the JSON parses. Then run:  python -P clean/validate.py NN
Fix every error it reports and every warning that is a real problem (a warning can be a false alarm:
leave those). Run it again until errors are 0.

Reply with: sids written, errors and warnings left after your fixes, and lines you were unsure of
(sid plus why), at most 20.
