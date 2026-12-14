# Verificación cruzada del despliegue
Revisor: un agente de IA sin contexto (Claude Sonnet), no una persona; una instancia nueva en cada pasada
Repositorio revisado: brandonhc33/leyrep-mvp-sn-gate-3, rama main (commit 8d0e8a5 en la primera pasada; un clon local con los arreglos en la segunda)
Fecha: 2026-12-13
Se siguió únicamente: README.md

El proyecto es individual y no hubo un compañero que hiciera la revisión. La
hizo un agente de IA que empezó sin el contexto del proyecto, en un clon limpio
y con solo el README (decisión D-10 de [decisiones](decisiones.md)). No
reemplaza la mirada de una persona: lee rápido y conoce proyectos parecidos, así
que puede pasar por alto lo que detendría a alguien nuevo.

Aparte del README, el agente recibió las reglas del equipo donde trabajaba: no
usar ni detener lo que ocupa los puertos 8000 y 8010, no tocar contenedores ni
imágenes de otros proyectos, no usar claves y no leer fuera de su carpeta. El
autor no intervino mientras trabajaba. Los hallazgos los escribió el agente, y
la decisión sobre cada uno, el autor.

Antes de la primera pasada se borraron las imágenes del proyecto, como pide la
autorrevisión del curso, para que se construyeran desde el clon. La caché de
construcción de Docker no se borró, así que el tiempo de construcción no es el
de un equipo nuevo.

## Resultado por criterio

Los de la primera pasada. La segunda dio los seis también como PASA.

- VC-1 (clon limpio): PASA - git clone y docker compose up -d --build construyeron las dos imágenes sin ningún archivo local del autor.
- VC-2 (configuración documentada): PASA - existe .env.example, y la tabla de variables del README dice para qué sirve cada una y marca GEMINI_API_KEY como secreto; desde el hallazgo 3 dice también dónde se crea la clave.
- VC-3 (arranque con un comando): PASA - docker compose up -d --build levanta los dos servicios; con el puerto 8000 ocupado, el README llevó a cambiar PUERTO_API en .env y el mismo comando funcionó (hallazgo 1).
- VC-4 (servicios sanos y alcanzables): PASA - api e interfaz quedaron healthy; /salud devolvió el JSON documentado, /docs respondió 200 y la página del 8080 sirvió su HTML, con la API en el 8020 en vez del 8000.
- VC-5 (comportamiento verificable): PASA - python -m verificacion.cliente_externo http://127.0.0.1:8020 cumplió 20 de 20 casos, después de la instalación para desarrollo (hallazgo 2).
- VC-6 (sin secretos y apagado limpio): PASA - buscar_secretos dio 5 de 5 en el repositorio y en las dos imágenes, y docker compose down no dejó contenedores ni redes del proyecto.

## Hallazgos
- Hallazgo 1 (VC-3): con el puerto 8000 ocupado por otro programa, docker compose up -d --build construyó las imágenes y falló con «ports are not available: ... bind: address already in use», y los dos contenedores quedaron en estado Created.
  Decisión: rechazado - «Problemas frecuentes» ya trae ese caso con el mensaje «address already in use», y con él el revisor cambió PUERTO_API y siguió sin ayuda. Los contenedores en Created se reemplazaron al volver a arrancar.
- Hallazgo 2 (VC-5): python -m verificacion.cliente_externo falló con «ModuleNotFoundError: No module named 'httpx2'», porque el párrafo de la tabla de casos no decía que necesita la instalación para desarrollo.
  Decisión: aceptado - el párrafo dice ahora que necesita la instalación para desarrollo, con el entorno activo, aunque el servicio corra en Docker.
- Hallazgo 3 (VC-2): la tabla de variables decía que GEMINI_API_KEY sale de Google AI Studio, pero no cómo obtenerla.
  Decisión: aceptado - la fila dice ahora que se crea con una cuenta de Google en https://aistudio.google.com/apikey.
- Hallazgo 4 (VC-4): tras ejecutar dos veces seguidas docker compose up -d --build, docker compose ps mostró la imagen de la interfaz como un identificador sha256 en vez de asistente-ley-rep/interfaz:0.1.0, con el servicio healthy.
  Decisión: rechazado - el README no pide comprobar esa columna, y los dos servicios quedaron sanos y respondieron. Parece un efecto de reconstruir dos veces seguidas; no se investigó más.
- Hallazgo 5 (VC-4): en la segunda pasada, con el puerto 8000 ocupado, curl http://127.0.0.1:8000/salud respondió «Not Found» antes de arrancar, y después hubo que cambiar a mano 8000 por 8020 en cada comando de comprobación.
  Decisión: rechazado - el paso 2 de «Cómo comprobar que funciona» existe para distinguir este servicio de otro programa, y «Problemas frecuentes» dice que con otro puerto se cambia el número en cada comando. Con eso el revisor siguió sin ayuda.
- Hallazgo 6 (VC-5): en la segunda pasada, el aviso de que la tabla de casos necesita la instalación para desarrollo se encontró al final de «Pruebas», lejos de «Cómo comprobar que funciona».
  Decisión: rechazado - el aviso está junto al comando que lo necesita, y con él el revisor siguió sin ayuda. «Cómo comprobar que funciona» no necesita la instalación para desarrollo.
- Hallazgo 7 (VC-5): en la segunda pasada, python -m verificacion.registrar_pruebas modificó docs/registro_pruebas.md en el clon, y el README no avisa de que el árbol de git queda modificado.
  Decisión: rechazado - escribir ese archivo es lo que hace el comando, y el README dice que deja su registro en él.
- Hallazgo 8 (VC-2): en la segunda pasada, la sección «Estado» del README decía que la verificación cruzada estaba hecha, y la sección «Verificación cruzada», al final, decía «Pendiente».
  Decisión: aceptado - la sección «Verificación cruzada» dice ahora que se hizo y enlaza este registro. Se corrigió después de la segunda pasada, y no hubo una tercera.

## Segunda pasada

La hizo otra instancia del agente, también sin contexto, sobre un clon local con
los arreglos de los hallazgos 2 y 3, antes de subirlos a GitHub. Los seis
criterios pasaron otra vez. El revisor encontró el aviso de la instalación para
desarrollo y vio en la tabla de variables dónde se crea la clave de Gemini: los
dos arreglos cumplen su función. Dejó los hallazgos 5 a 8.

## Lo que esta revisión no comprobó
- La página en un navegador: el revisor no tenía uno. Comprobó con curl que la
  página responde y que la API devuelve lo que la página muestra, pero no el
  formulario ni la lista de fuentes en pantalla. Que la página llega a la API
  lo comprueba `verificar_stack` (STK-5), que el revisor no ejecutó.
- El camino sin Docker y el modelo real: no se pedían como criterio, y el
  revisor no podía usar claves.
- El tiempo de construcción sin caché que cita el README.
