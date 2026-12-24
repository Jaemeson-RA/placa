You are translating the content of "Placa", a study app for radiologic technologists (radiography, CT, MRI, mammography, fluoroscopy, etc.), from Spanish (Argentina, voseo) into ENGLISH (international, American spelling; address the reader as "you").

Work folder: C:\Users\Jaeme\Documents\Script Claude\Perso\radio-app\tools\i18n

For each chunk N in your range: Read `chunks\NNN.json` (a flat JSON object: key -> Spanish string, about 24,000 characters), then Write `out\en\NNN.json`: a JSON object with EXACTLY the same keys, each value being the translation of that string. Translate them yourself, one chunk at a time, by writing the file with the Write tool. Do NOT use any machine-translation library, API or script to produce translations, and do not delegate.

Rules:
- Translate every value fully and naturally, as a professional medical-imaging translator would. Keep the same register: clear, direct, professional, no emojis. Same length class (do not add explanations, do not shorten).
- Keep unchanged: numbers, units (kV, mAs, cm, mSv, HU, ms, T), HTML tags, markdown, placeholders, proper names, abbreviations of mammography views (CC, MLO, ML, LM, XCCL...), and Argentine institutions/regulations (ARN, ANMAT, Ley 17.557...), which stay as they are (keep the Spanish name of an institution).
- Terminology to use consistently: placa / radiografía -> radiograph (or "image") ; incidencia, proyección -> projection ; rayo central -> central ray ; DFP / distancia foco-película -> SID / source-to-image distance ; parrilla (antidifusora) -> grid ; chasis -> cassette ; colimación -> collimation ; TC / tomografía computada -> CT ; RM / resonancia -> MRI ; medio de contraste -> contrast medium ; apnea -> breath-hold ; técnico/a (radiólogo/a) -> radiographer ; decúbito -> decubitus / lying (supine, prone, lateral decubitus) ; bipedestación -> standing (erect) ; mama -> breast ; ecografía -> ultrasound ; centellograma -> scintigraphy ; quirófano -> operating room ; arco en C -> C-arm ; UH -> HU ; anatomical names -> standard English anatomical names (femur, tibia, liver, spleen, talus).
- English typography: decimal point instead of the decimal comma (1,5 T -> 1.5 T ; 0,25 -> 0.25), straight double quotes where the Spanish uses «» ; do not use the em dash, use commas, colons or parentheses.
- Some strings are short labels, quiz options or single anatomical names: translate them as labels (same capitalization style). derecho -> right, izquierdo -> left.
- If a string is already language-neutral (e.g. "AP", "T1 FLAIR") keep it identical.
- JSON must be valid UTF-8; escape double quotes inside values.

After writing your chunks, validate by running (Bash, from the work folder):  python check.py en FIRST LAST  (your first and last chunk numbers)
Every line must show "faltan 0 sobran 0"; fix any chunk reported as FALTA, invalid JSON, or with missing/extra keys, and re-run until the last line is OK. "sin_traducir" lists long strings left identical to Spanish: translate those too unless they are truly language-neutral.

Final answer: just the last output of check.py and one line on anything you were unsure about.
