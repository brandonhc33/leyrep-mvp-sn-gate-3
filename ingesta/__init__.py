"""Conversión de los PDF oficiales en los textos que lee el servicio.

Cada módulo convierte una norma: lee el PDF de su carpeta en `datos/normas/` y
escribe el texto corrido (`.txt`) y un JSON con un fragmento por artículo. El
servicio no importa nada de este paquete; solo lee los archivos que produce.
"""
