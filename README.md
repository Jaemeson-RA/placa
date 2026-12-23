# Placa

Atlas 3D y práctica de radiología para técnicas y técnicos: anatomía por capas, reparos óseos de posicionamiento, incidencias de Rx, protocolos de TC y RM, visor de cortes, casos prácticos y preguntas.

Aplicación web estática (sin compilación) que se puede instalar en el teléfono desde el navegador. El contenido es material de estudio y no reemplaza los protocolos de cada servicio.

## Créditos y licencias

- Modelo anatómico 3D: BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japón. Las mallas derivadas de `web/model/` se comparten bajo la misma licencia.
- Capa de ligamentos y articulaciones (`web/model/ligamentos.bin`): Z-Anatomy (https://github.com/Z-Anatomy/Models-of-human-anatomy), CC BY-SA 4.0, derivada a su vez de BodyParts3D. Mallas alineadas y simplificadas con `tools/za_export.py` y `tools/build_joints.py`; la versión derivada se comparte bajo CC BY-SA 4.0.
- Capa de órganos femeninos (`web/model/mujer.bin`, modelo «Mujer» del atlas): HuBMAP CCF 3D Reference Object Library (https://github.com/hubmapconsortium/ccf-3d-reference-object-library), Visible Human Female, CC BY 4.0. Mallas alineadas con la pelvis y el tórax del modelo base y simplificadas con `tools/build_female.py`; nombres con `tools/names_female.py`.
- Estudios del visor de cortes (`web/vol/`): LIDC-IDRI y CT Lymph Nodes (The Cancer Imaging Archive, CC BY 3.0) y BOLD5000 (OpenNeuro ds001499, CC0). Las citas completas están en `web/vol/index.json` y en la pantalla Créditos.
- Imágenes: Wikimedia Commons, cada una con su autor y licencia en `web/content/images.json`.
- Tipografía Inter (SIL OFL), íconos Lucide (ISC), three.js (MIT).
