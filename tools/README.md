# Conversor HTML5 a LaTeX

Herramienta en Python (`html2latex.py`) para convertir artículos científicos redactados en HTML5 + MathJax (`.html`) hacia LaTeX (`.tex`) siguiendo convenciones claras.

La propuesta es invertir el camino habitual: escribir y revisar con comodidad en HTML (en PC o celular, con vista previa inmediata y fórmulas ya en LaTeX) y generar el `.tex` cuando haga falta, sin reescribir el documento ni depender de un conversor inverso.

## Opción 1: Usar en Google Colab (Recomendado — Sin instalar nada)
Ideal si no tienes Python instalado en tu computadora o trabajas desde un dispositivo móvil.

1. Abre [Google Colab](https://colab.research.google.com/) y crea un nuevo cuaderno.
2. Pega todo el código de `html2latex.py` en una celda y presiona el botón **Play** (▶).
3. Haz clic en el botón **Elegir archivos** que aparecerá abajo y selecciona tu archivo `.html`.
4. Al terminar, el archivo `.tex` se descargará automáticamente.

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

## Compilar el `.tex` a PDF
Una vez obtenido tu archivo `.tex`, puedes compilarlo para generar el PDF final en tu PC utilizando distribuciones gratuitas como **MiKTeX** o **TeX Live** (junto con editores como **TeXstudio**), o bien hacerlo de forma rápida y sin instalar nada desde el navegador en la plataforma online [Overleaf](https://overleaf.com).

## Convenciones HTML soportadas
* **Estructura disciplinada:** Usa etiquetas HTML semánticas y claras (`<h1>`, `<h2>`, `<h3>`, `<p>`, `<ul>`, `<li>`, `<a>`, etc.) en lugar de maquetación desordenada.
* **Portada y metadatos:** Extrae automáticamente título, autor, licencia, ORCID, año, ciudad, país, resumen, palabras clave y notas mediante los identificadores `myTitle`, `myName`, `myLicense`, `myOrcid`, `myYear`, `myCity`, `myCountry`, `myAbstract`, `myKeywords` y `myNotes`.
* **Marcadores del PDF:** Todos los `<h2>` y `<h3>` se indexan automáticamente en el índice de marcadores, excepto aquellos que incluyan `class="nop"`.
* **Matemática:** Conserva intactos los bloques LaTeX (`$...$`, `$$...$$`, `\(...\)`, `\[...\]`) procesados con MathJax.

## Licencias

* **Contenido y artículo:** Distribuido bajo licencia [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).
* **Herramientas y scripts (`/tools`):** Código fuente distribuido bajo licencia [MIT](../tools/LICENSE).

---

> **Aviso:** El desarrollo de las herramientas y scripts de la carpeta `tools/` ha sido trasladado a su propio repositorio independiente: **[myHTML Suite](https://github.com/aphysica/myHTML/)**. Esta carpeta se conservará temporalmente como referencia y será eliminada en la próxima actualización general del artículo.

---

*Usar script con precaución — borrador en evolución*

*Desarrollado por Alex y Gemini*

*Versión: 0.0.2*
