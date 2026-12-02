# Conversor HTML5 a LaTeX

Herramienta personal en Python (`html2latex.py`) para convertir artículos escritos en HTML5 (`.html`) al formato editorial en LaTeX (`.tex`).

## Opción 1: Usar en Google Colab (Recomendado — Sin instalar nada)
Ideal si no tienes Python instalado en tu computadora.

1. Abre [Google Colab](https://colab.research.google.com/) y crea un nuevo cuaderno.
2. Pega todo el código de `html2latex.py` en una celda y presiona el botón **Play** (▶).
3. Haz clic en el botón **Elegir archivos** que aparecerá abajo y selecciona tu archivo `.html`.
4. Al terminar, el archivo `.tex` se descargará automáticamente en tu computadora.

## Opción 2: Usar en tu Computadora (Windows / Linux / Mac)

### Requisitos (solo la primera vez)
Necesitas tener **Python 3** y la librería `beautifulsoup4`. Si aún no la tienes, abre una terminal y ejecuta:
```bash
pip install beautifulsoup4
```

### Pasos para convertir
1. Guarda la página web que quieres convertir con el nombre **`index.html`**.
2. Coloca ese archivo **`index.html` en la misma carpeta** donde está `html2latex.py`.
3. Ejecuta el script (`python html2latex.py`).
4. El archivo `.tex` resultante aparecerá en esa misma carpeta.

## Convenciones HTML soportadas
* **Portada y metadatos:** Extrae automáticamente título, autor, licencia, ORCID, año, lugar, país, resumen y palabras clave mediante los identificadores `myTitle`, `myName`, `myLicense`, `myOrcid`, `myYear`, `myLocal`, `myCountry`, `myAbstract` y `myKeywords`.
* **Marcadores del PDF:** Todos los `<h2>` y `<h3>` se indexan automáticamente en el índice de marcadores, excepto aquellos que incluyan `class="nop"`.
* **Matemática:** Conserva intactos los bloques LaTeX (`$...$`, `$$...$$`, `\(...\)`, `\[...\]`).

## Licencias

* **Contenido y artículo:** Distribuido bajo licencia [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).
* **Herramientas y scripts (`/tools`):** Código fuente distribuido bajo licencia [MIT](../tools/LICENSE).

---

*Desarrollado por Alex y Gemini*

*Usar script con precaución*

*Versión: 0.0.1*

