# Diagnósticos de integración

Una nota por cada fallo que apareció al juntar las piezas, con lo que dijo
cada nivel y lo que quedó para evitarlo.

## Fallo 1: 500 al consultar, por un campo renombrado (provocado)

Se provocó a propósito el 4 de diciembre de 2026, para ensayar el método de
diagnóstico y probar la guardia de contratos: en `recuperar`, la clave
`texto` de cada fragmento se renombró a `contenido`.

- Síntoma: la página y la API responden 500 con `error_interno`.
- Servicios (`/salud`): la interfaz y la API responden `ok`. No es un problema
  de arranque ni de red.
- Interfaz y API: el mismo 500 por los dos caminos. La interfaz queda
  descartada.
- Registro de la API: `consulta_con_error` con el motivo
  `contrato_incumplido:recuperar`, y la línea «recuperar no cumple su
  contrato: 0.texto: Field required; 0.contenido: Extra inputs are not
  permitted». Ninguna de las dos trae la pregunta.
- Cadena paso a paso (`python -m verificacion.diagnostico`): `recuperar`
  termina bien y entrega la clave `contenido`; `construir_prompt` falla con
  `KeyError: 'texto'`.
- Pruebas parciales: falla `test_contrato_de_recuperar`.
- Dónde se rompió: `recuperar` entregó otro nombre de campo.
- Arreglo: `recuperar` vuelve a entregar `texto`. Se arregla quien se apartó
  del contrato.
- Qué lo evita: `exigir()` en la frontera (`servicio/contratos.py`) y
  `tests/parciales/test_contratos.py`.

Lo que enseñó sobre las pruebas: con el defecto fallaban 18 pruebas parciales
de 64, entre ellas las del prompt y las del modelo, que no tenían la culpa.
Armaban su entrada llamando a `recuperar`. Se cambiaron por fragmentos y un
prompt escritos a mano. Con el mismo defecto fallan ahora 11: la de contrato
de `recuperar` y las que recorren la cadena completa.

## Fallo 2: 0 de 19 casos contra un servicio que no era el propio

Ocurrió el 4 de diciembre de 2026, al ejecutar por primera vez la tabla de
casos contra el servicio en marcha.

- Síntoma: el cliente externo dio 0 de 19 casos y el registro de pruebas quedó
  escrito con ese resultado.
- Dónde se rompió: fuera del proyecto. El puerto 8000 del equipo ya lo usaba
  otro programa. El servicio no pudo abrir el puerto y el cliente le preguntó
  al otro programa, que respondió a su manera.
- Causa: se dio por hecho que lo que responde en el puerto es el servicio
  propio.
- Arreglo: se ejecutó en el puerto 8010 y el registro se generó de nuevo, con
  19 de 19.
- Qué lo evita: la composición acepta `PUERTO_API` y `PUERTO_INTERFAZ`, los
  verificadores leen los puertos de la composición, y el README lo trata en
  «Problemas frecuentes». Además, el cliente externo y el registro de pruebas
  comprueban en `/salud` que responde este servicio antes de ejecutar los
  casos, y si no es así terminan sin escribir el registro. La prueba es
  `tests/test_cliente_externo.py`.
