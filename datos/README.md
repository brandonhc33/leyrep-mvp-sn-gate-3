# Datos del servicio

Solo hay textos oficiales y públicos. No hay datos de empresas ni de personas.

## Normas (`normas/`)

| Norma | Carpeta | Versión | Origen |
| --- | --- | --- | --- |
| Ley 20.920 | `normas/ley_20920/` | Publicada el 01-06-2016 | [Ley Chile, BCN](https://www.bcn.cl/leychile/navegar?idNorma=1090894) |
| DS 12/2020, envases y embalajes | `normas/ds_12_2020/` | Publicado el 16-03-2021 | [Diario Oficial](https://www.diariooficial.interior.gob.cl/publicaciones/2021/03/16/42906/01/1910141.pdf) |
| DS 8/2019, neumáticos | `normas/ds_8_2019/` | Publicado el 20-01-2021 | [Diario Oficial](https://www.diariooficial.interior.gob.cl/publicaciones/2021/01/20/42859/01/1881886.pdf) |

Cada carpeta tiene el PDF de origen, el texto corrido (`.txt`) y un JSON con un
fragmento por artículo, que es lo que lee el servicio. Cada fragmento guarda la
referencia del artículo, la versión, el enlace y el hash SHA-256 del PDF.

El `.txt` y el JSON salen del PDF con los programas del paquete `ingesta/`,
uno por norma. Repetir la conversión da los mismos archivos, byte a byte, y
`tests/test_ingesta.py` lo comprueba:

```bash
python -m ingesta.ley_20920
python -m ingesta.ds_12_2020
python -m ingesta.ds_8_2019
```

La Ley 20.920 y el DS 12/2020 son copias sin cambios de los archivos que se
prepararon para el Gate 2. Las tablas de metas del DS 12/2020 (artículos 21,
23, 35 y 36) vienen como imágenes en el PDF. Se transcribieron con asistencia
de IA, en dos lecturas que coincidieron, y están en
`normas/ds_12_2020/tablas.json`.

El DS 8/2019 se descargó del Diario Oficial el 04-12-2026 (CVE 1881886,
SHA-256 `0a559142771d6c3c9d69df4364d5f91317fbd01a55f5ff42c95391802f7863b8`).
Tiene 34 artículos y cinco transitorios, y no trae tablas en imágenes: las
metas van como texto. Sobre su conversión:

- El texto de los artículos se contrastó palabra por palabra con una segunda
  extracción, hecha con `pdftotext`. Las únicas diferencias fueron los
  títulos de sección, que no pertenecen a ningún artículo, y los espacios de
  los subíndices.
- Los subíndices de las fórmulas (artículos 18 y 24 y primero transitorio)
  quedan en la misma línea: «NCi-1» es N con subíndice C, i-1.
- La toma de razón de la Contraloría trae un alcance sobre el inciso segundo
  del artículo 28. Está en el `.txt`, pero no en el JSON, así que el servicio
  no lo cita.
- La conversión se hizo con asistencia de IA. Falta que una persona lea el
  texto convertido.

Ninguna de las tres copias comprueba modificaciones posteriores a su fecha de
publicación.

## Normas activas (`normas_activas.json`)

Una norma entra al índice solo si este archivo la nombra con la huella de su
texto. Si el texto cambia, la huella deja de coincidir y el índice no se
construye. La huella cubre el texto ya cortado en fragmentos, así que también
cambia si cambia el corte: el 4 de diciembre de 2026 se recalcularon las tres
al unir los trozos de menos de 200 caracteres con su vecino, sin tocar el
texto. Hoy son 300 fragmentos (96 de la ley, 129 del DS 12/2020 y 75 del
DS 8/2019). Para ver las huellas actuales:

```bash
python -m servicio.indexar --huellas
```

## Registro de estado (`estado_productos.json`)

Resumen del estado normativo de cinco productos prioritarios que no tienen
metas exigibles. Cada entrada sale del acto oficial enlazado, con dos fechas:
`fecha` es la de publicación del acto y `revisado` es el día en que se leyó.

| Producto | Acto leído | Leído el |
| --- | --- | --- |
| Aceites lubricantes | Res. Ex. 6.792/2026, Diario Oficial del 03-12-2026 (CVE 2911854) | 10-12-2026 |
| Baterías | Res. Ex. 6.792/2026, Diario Oficial del 03-12-2026 (CVE 2911854) | 10-12-2026 |
| Textiles | Res. Ex. 6.792/2026, Diario Oficial del 03-12-2026 (CVE 2911854) | 10-12-2026 |
| Aparatos eléctricos y electrónicos | DS 22/2025, Diario Oficial del 07-05-2026 (CVE 2805526) | 10-12-2026 |
| Pilas | DS 22/2025, Diario Oficial del 07-05-2026 (CVE 2805526) | 10-12-2026 |

El registro no comprueba actos posteriores a los que cita.

La Res. Ex. 6.792/2026 del Ministerio del Medio Ambiente pide a los
productores de productos prioritarios informar cuánto introdujeron al mercado
en 2025, hasta el 31 de diciembre de 2026. En sus considerandos resume el
estado de cada producto, y de ahí salen las entradas de aceites, baterías y
textiles. Antes citaban el último acto propio de cada producto: la Res. Ex.
5.193/2026, el extracto de la Res. Ex. 821/2026 y la Res. Ex. 3.914/2025, que
las entradas siguen nombrando. Con la resolución nueva se supo que el proceso
de baterías está en la etapa de proyecto definitivo y que el de textiles se
inició con la Res. Ex. 1.064/2026. También se escribieron con asistencia de IA
y falta que una persona las contraste con el acto.

Las pilas y los aparatos eléctricos y electrónicos sí tienen decreto de metas,
el DS 22/2025, pero el servicio no lo indexa: el registro avisa que existe, da
su enlace y dice desde cuándo rigen sus metas. Se agregaron porque, sin ellos,
una pregunta sobre esos productos recibía solo los artículos generales de la
ley, sin aviso de que hay un decreto propio. Sobre la entrada:

- El decreto rige desde su publicación, salvo sus títulos III (metas) y IV
  (obligaciones asociadas), que entran en vigencia 24 meses después
  (artículo 49). La fecha resultante, el 7 de mayo de 2028, la confirma el
  considerando 21 de la Res. Ex. 6.792/2026 del Ministerio del Medio Ambiente
  (Diario Oficial del 03-12-2026, CVE 2911854).
- La entrada se escribió con asistencia de IA a partir del texto del PDF
  oficial. Falta que una persona la contraste con el decreto.
- Cuando una pregunta nombra un producto del registro, responde el registro y
  no se buscan artículos de la ley. Si nombra dos, responde el primero que
  aparece en el archivo. «Pila» y «pilas» no cuentan cuando las sigue «de» y
  otro producto prioritario, porque ahí significan montón: «una pila de
  neumáticos» se responde con las normas. Los productos con decreto indexado
  (neumáticos, envases y embalajes) están en `CON_DECRETO_INDEXADO`, en
  `servicio/estado.py`.
