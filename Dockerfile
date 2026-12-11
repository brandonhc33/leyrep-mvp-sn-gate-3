# Imagen del servicio (la API). La interfaz web tiene la suya en interfaz/.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Solo lo que el servicio usa al ejecutarse: el código y las normas ya convertidas.
COPY servicio/ servicio/
COPY datos/ datos/

RUN useradd --create-home --uid 10001 app \
    && mkdir indice_normas \
    && chown app indice_normas
USER app

# El índice local por palabras no usa clave ni red: queda construido en la imagen.
RUN python -m servicio.indexar

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
