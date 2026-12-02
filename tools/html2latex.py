# ==============================================================================
# Conversor HTML5 a LaTeX
# Uso en Google Colab: Ejecuta y sube tu archivo .html cuando aparezca el botón.
# Uso en PC: Guarda tu página como "index.html" en esta carpeta y ejecuta el script.
# Desarrolladores: Alex y Gemini ( Licencia: MIT )
# Versión: 0.0.1 ( Usar el script con precaución )
# ==============================================================================

import os
import re
import glob
import time
import random
from bs4 import BeautifulSoup, NavigableString

# ==============================================================================
# 1. DETECCIÓN AUTOMÁTICA DE ENTORNO (COLAB vs PC) Y CARGA DEL HTML
# ==============================================================================
try:
    from google.colab import files as colab_files
    EN_COLAB = True
except ImportError:
    EN_COLAB = False

def decodificar_bytes_seguro(datos_bytes):
    for enc in ("utf-8", "cp1252", "latin1"):
        try:
            return datos_bytes.decode(enc)
        except UnicodeDecodeError:
            continue
    return datos_bytes.decode("utf-8", errors="replace")

html = ""
if EN_COLAB:
    for archivo_viejo in glob.glob("*.html") + glob.glob("*.tex"):
        try:
            os.remove(archivo_viejo)
        except:
            pass

    print("Selecciona tu archivo HTML en el botón de abajo:")
    subidos = colab_files.upload()
    if not subidos:
        raise ValueError("No se subió ningún archivo.")
    nombre_original = next(iter(subidos))
    html = decodificar_bytes_seguro(subidos[nombre_original])
    nombre_base, _ = os.path.splitext(os.path.basename(nombre_original))
    if os.path.exists(nombre_original):
        os.remove(nombre_original)
    carpeta_salida = "."
else:
    carpeta_script = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(carpeta_script, "index.html")
    if not os.path.exists(ruta):
        raise FileNotFoundError(
            f"\n[!] No se encontró 'index.html'.\n"
            f"Guarda tu página web con el nombre 'index.html' en esta carpeta:\n{carpeta_script}"
        )
    with open(ruta, "rb") as f:
        html = decodificar_bytes_seguro(f.read())
    nombre_base = "index"
    carpeta_salida = carpeta_script

soup = BeautifulSoup(html, 'html.parser')

# Detección automática del idioma del HTML (español por defecto)
html_tag = soup.find('html')
lang_attr = html_tag.get('lang', 'es') if html_tag else 'es'
idioma_activo = lang_attr.split('-')[0].strip().lower() or "es"


# ==============================================================================
# 2. DETECTAR IDs ENLAZADOS PARA HIPERVÍNCULOS INTERNOS
# ==============================================================================
ids_enlazados = set()

for a_tag in soup.find_all('a', href=True):
  href = a_tag['href'].strip()
  if href.startswith('#') and len(href) > 1:
    ids_enlazados.add(href[1:])


# ==============================================================================
# 3. MOTOR DE CONVERSIÓN HTML -> LATEX LIMPIO (ESTILO EDITORIAL + FÍSICA)
# ==============================================================================
def escapar_latex_seguro(texto):
    s = chr(36)
    # Separación segura de bloques matemáticos ($...$ o $$...$$)
    patron_simple = re.compile(r'(\x24\x24.*?\x24\x24|\x24.*?\x24|\\\[.*?\\\]|\\\(.*?\\\))', flags=re.DOTALL)
    partes = re.split(patron_simple, texto)
    resultado = []
    
    for parte in partes:
        if parte.startswith((s, r'\[', r'\(')):
            resultado.append(parte)
        else:
            parte = parte.replace('\u00a0', '<<NBSP>>')
            parte = parte.replace('\\', r'\textbackslash{}')
            parte = parte.replace('{', r'\{')
            parte = parte.replace('}', r'\}')
            parte = parte.replace('&', r'\&')
            parte = parte.replace('%', r'\%')
            parte = parte.replace('#', r'\#')
            parte = parte.replace('_', r'\_')
            parte = parte.replace('^', r'\textasciicircum{}')
            parte = parte.replace('~', r'\textasciitilde{}')
            parte = parte.replace('\u00b7', r'\textperiodcentered{}')
            parte = parte.replace('<<NBSP>>', '~')
            resultado.append(parte)
            
    return "".join(resultado)

def escapar_url_latex(url):
    return url.replace('#', r'\#').replace('%', r'\%')


def convertir_tabla_latex(nodo_tabla):
    filas = nodo_tabla.find_all('tr')
    if not filas:
        return ""
    
    matriz = []
    max_cols = 0
    
    for tr in filas:
        celdas = tr.find_all(['th', 'td'])
        fila_txt = ["".join(html_a_latex(h) for h in c.children).strip() for c in celdas]
        max_cols = max(max_cols, len(fila_txt))
        matriz.append(fila_txt)
        
    if max_cols == 0:
        return ""
        
    alineacion = "l" * max_cols
    lineas = [
        "\\begin{table}[h]",
        "\\centering",
        f"\\begin{{tabular}}{{{alineacion}}}",
        "\\hline"
    ]
    
    for idx, fila in enumerate(matriz):
        while len(fila) < max_cols:
            fila.append("")
        lineas.append(" & ".join(fila) + " \\\\")
        if idx == 0:
            lineas.append("\\hline")
            
    lineas.extend([
        "\\hline",
        "\\end{tabular}",
        "\\end{table}\n"
    ])
    return "\n".join(lineas)

# Control de estado y nodos ya extraídos en la portada
tras_encabezado = False
nodos_portada_usados = set()

def html_a_latex(nodo):
    global tras_encabezado
    
    if isinstance(nodo, NavigableString):
        return escapar_latex_seguro(str(nodo))
    
    if id(nodo) in nodos_portada_usados:
        return ""
    
    tag = nodo.name
    if tag in ['nav', 'button', 'script', 'style', 'footer']:
        return ""
    
    clases = nodo.get('class', [])
    if any(c.lower() in ['toolbar', 'botones', 'controls'] for c in clases):
        return ""
    
    if tag == 'hr':
        tras_encabezado = False
        return "\n\\medskip\\noindent\\rule{\\linewidth}{0.4pt}\\medskip\n\n"
    
    if tag == 'pre':
        tras_encabezado = False
        return f"\n\\begin{{verbatim}}\n{nodo.get_text()}\n\\end{{verbatim}}\n\n"
    
    if tag == 'table':
        tras_encabezado = False
        return "\n" + convertir_tabla_latex(nodo) + "\n"
    
    ancla_latex = ""
    nodo_id = nodo.get('id')
    if nodo_id and nodo_id in ids_enlazados:
        ancla_latex = f"\\hypertarget{{{nodo_id}}}{{}}"
    
    contenido = "".join(html_a_latex(hijo) for hijo in nodo.children)
    
    if tag == "h2":
      titulo_limpio = contenido.strip()
      espacio_abajo = "\\vspace{+1.20em}"

      # Si es la introducción, compensamos el espacio extra que deja \end{center}
      if nodo.get("id") == "intro":
        espacio_arriba = "\n\\vspace{-1.20em}\n\n"
      elif tras_encabezado:
        espacio_arriba = ""
      else:
        espacio_arriba = "\n\\vspace{+1.20em}\n\n"

      tras_encabezado = True

      if "nop" in nodo.get("class", []):
        return f"{espacio_arriba}{ancla_latex}{{\\centering\\subsection*{{{titulo_limpio}}}}}\n\n{espacio_abajo}\n\n"
      else:
        return f"{espacio_arriba}{ancla_latex}{{\\centering\\subsection*{{{titulo_limpio}}}}}\\addcontentsline{{toc}}{{subsection}}{{{titulo_limpio}}}\n\n{espacio_abajo}\n\n"

    if tag == "h3":
      titulo_limpio = contenido.strip()
      espacio = "\\vspace{+1.20em}"
      espacio_arriba = "" if tras_encabezado else f"\n{espacio}\n\n"
      tras_encabezado = True

      if "nop" in nodo.get("class", []):
        # Los que tienen class="nop" (NO indexar)
        return f"{espacio_arriba}{ancla_latex}{{\\centering\\subsubsection*{{{titulo_limpio}}}}}\n\n{espacio}\n\n"
      else:
        # Los que NO tienen class="nop" (SÍ indexar)
        return f"{espacio_arriba}{ancla_latex}{{\\centering\\subsubsection*{{{titulo_limpio}}}}}\\addcontentsline{{toc}}{{subsubsection}}{{{titulo_limpio}}}\n\n{espacio}\n\n"

    elif tag == "p":
      texto_limpio = contenido.strip()
      if not texto_limpio and not ancla_latex:
        return ""
      vsp = "\\vspz" if tras_encabezado else "\\vsps"
      tras_encabezado = False
      return f"{ancla_latex}{vsp} \\par \\noindent {texto_limpio}\n\n"
        
    elif tag in ['b', 'strong']:
        return f"{ancla_latex}\\textbf{{{contenido}}}"
    elif tag in ['i', 'em']:
        return f"{ancla_latex}\\textit{{{contenido}}}"
    elif tag == 'u':
        return f"{ancla_latex}\\underline{{{contenido}}}"
    elif tag == 'small':
        return f"{ancla_latex}{{\\small {contenido}}}"
    elif tag == 'sup':
        return f"{ancla_latex}\\textsuperscript{{{contenido}}}"
    elif tag == 'sub':
        return f"{ancla_latex}\\textsubscript{{{contenido}}}"
    elif tag == 'code':
        return f"{ancla_latex}\\texttt{{{contenido}}}"
    elif tag == 'blockquote':
        tras_encabezado = False
        return f"\n{ancla_latex}\\begin{{quote}}\n{contenido.strip()}\n\\end{{quote}}\n\n"
    elif tag == "ul":
      vsp = "\\vspz" if tras_encabezado else "\\vsps"
      tras_encabezado = False
      return f"{ancla_latex}{vsp} \\par \\noindent \\begin{{itemize}}\n{contenido}\\end{{itemize}}\n\n"
    elif tag == "ol":
      vsp = "\\vspz" if tras_encabezado else "\\vsps"
      tras_encabezado = False
      return f"{ancla_latex}{vsp} \\par \\noindent \\begin{{enumerate}}\n{contenido}\\end{{enumerate}}\n\n"
    elif tag == "li":
      es_primero = nodo.find_previous_sibling("li") is None
      espacio_li = "\\vspt " if es_primero else "\\vspl "
      return f"  {espacio_li}\\item {ancla_latex}{contenido.strip()}\n"
    elif tag == 'br':
        return " \\\\\n"
    elif tag == 'a':
        href = nodo.get('href', '').strip()
        texto_link = contenido.strip()
        if href.startswith('#') and len(href) > 1:
            destino = href[1:]
            return f"{ancla_latex}\\hyperlink{{{destino}}}{{{texto_link}}}"
        elif href.startswith('http://') or href.startswith('https://'):
            url_segura = escapar_url_latex(href)
            return f"{ancla_latex}\\href{{{url_segura}}}{{{texto_link}}}"
        else:
            return f"{ancla_latex}{texto_link}"
    else:
        return f"{ancla_latex}{contenido}"


# ==============================================================================
# 4. GENERADOR DE PREÁMBULO Y PORTADA DINÁMICA
# ==============================================================================
def construir_preambulo(idioma, meta_datos, portada_datos):
    mapa_babel = {
        "es": "spanish",
        "en": "english",
        "pt": "portuguese",
        "fr": "french",
        "de": "german"
    }
    babel_lang = mapa_babel.get(idioma, "spanish")
    french_line = "\\frenchspacing" if idioma == "es" else "%\\frenchspacing"
    s = chr(36)
    
    # Metadatos para hyperref (desde <head>)
    pdf_title = meta_datos.get("title", portada_datos.get("title", ""))
    pdf_author = meta_datos.get("author", portada_datos.get("author", ""))
    pdf_subject = meta_datos.get("description", "")
    pdf_keywords = meta_datos.get("keywords", "")
    
    lineas = [
        "\\documentclass[10pt,fleqn]{article}",
        "%\\documentclass[a4paper,10pt]{article}",
        "",
        "%\\documentclass[letterpaper,10pt]{article}",
        "",
        "%\\usepackage[dvips]{geometry}",
        "%\\geometry{papersize={162.0mm,240.0mm}}",
        "%\\geometry{totalwidth=141.0mm,totalheight=204.0mm}",
        "\\usepackage[papersize={162.0mm,240.0mm},totalwidth=141.0mm,totalheight=204.0mm]{geometry}",
        "",
        f"\\usepackage[{babel_lang}]{{babel}}",
        "\\usepackage[utf8]{inputenc}",
        "%\\usepackage[latin1]{inputenc}",
        "%\\usepackage[T1]{fontenc}",
        "%\\usepackage{ae,aecompl}",
        "%\\usepackage{mathptmx}",
        "%\\usepackage{pslatex}",
        "%\\usepackage{lmodern}",
        "\\usepackage{amsfonts}",
        "\\usepackage{amsmath}",
        "\\usepackage{amssymb}",
        "\\usepackage{amssymb}",
        "%\\usepackage{graphicx}",
        "%\\usepackage{booktabs}",
        "%\\usepackage{siunitx}",
        "%\\usepackage{physics}",
        "%\\usepackage{float}",
        "%\\usepackage{bm}",
        "",
        french_line,
        "",
        "% Date 1",
        "\\usepackage{hyperref}",
        "\\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue,bookmarksopen=true}",
        "\\hypersetup{bookmarksnumbered=true,pdfstartview=FitH,pdfpagemode=UseOutlines}",
        "%\\hypersetup{bookmarksnumbered=true,pdfstartview=FitH,pdfpagemode=UseNone}",
        f"\\hypersetup{{pdftitle={{{pdf_title}}}}}",
        f"\\hypersetup{{pdfauthor={{{pdf_author}}}}}"
    ]
    
    if pdf_subject:
        lineas.append(f"\\hypersetup{{pdfsubject={{{pdf_subject}}}}}")
    if pdf_keywords:
        lineas.append(f"\\hypersetup{{pdfkeywords={{{pdf_keywords}}}}}")
          
    lineas.extend(["", "% Date 2"])
    
    lineas.append(f"\\newcommand{{\\myTitleA}}{{{portada_datos['title']}}}")
    
    lineas.append(f"\\newcommand{{\\myTitleB}}{{{portada_datos['title'].upper()}}}")
 
    if portada_datos.get("author"):
        lineas.append(f"\\newcommand{{\\myName}}{{{portada_datos['author']}}}")
        
    if portada_datos.get("license"):
        lineas.append(f"\\newcommand{{\\myLicense}}{{{portada_datos['license']}}}")
        
    if portada_datos.get("orcid"):
        orcid_seguro = escapar_url_latex(portada_datos["orcid"])
        lineas.append(f"\\newcommand{{\\myOrcid}}{{{orcid_seguro}}}") 
 
    if portada_datos.get("year"):
        lineas.append(f"\\newcommand{{\\myYear}}{{{portada_datos['year']}}}")
        
    if portada_datos.get("local"):      
        lineas.append(f"\\newcommand{{\\myLocal}}{{{portada_datos['local']}}}")
        
    if portada_datos.get("country"):
        lineas.append(f"\\newcommand{{\\myCountry}}{{{portada_datos['country']}}}")
        
    abstract_tex = portada_datos.get("abstract", "")
    
    lineas.append(f"\\newcommand{{\\myAbstract}}{{{abstract_tex}}}")
    
    keywords_tex = portada_datos.get("keywords", "")
    
    lineas.append(f"\\newcommand{{\\myKeywords}}{{{keywords_tex}}}")
        
    lineas.extend([
        "",
        "% Macros de espaciado vertical manual para párrafos",
        "\\newcommand{\\vspz}{}",
        "\\newcommand{\\vsps}{\\medskip}",
        "\\newcommand{\\vspt}{}",
        "\\newcommand{\\vspl}{}",
        "\\newcommand{\\vspa}{\\smallskip}",
        "\\newcommand{\\vspb}{\\medskip}",
        "\\newcommand{\\vspc}{\\bigskip}",
        "",
        "\\setlength{\\arraycolsep}{1.74pt}",
        "",
        "\\newcommand{\\vet}{\\smallskip}",
        "\\newcommand{\\vek}{\\bigskip \\medskip}",
        "",
        "%\\ccl Attribution 4.0 International License",
        "%\\cct Attribution 4.0 International License",
        f"%\\newcommand{{\\ccl}}{{{s}{{\\large{{\\textcircled{{\\raisebox{{+0.8pt}}{{{{\\scriptsize{{{{\\textsf{{cc}}}}}}}}}}}}}}}}{s}\\;}}",
        f"%\\newcommand{{\\cct}}{{{s}{{\\normalsize{{\\textcircled{{\\raisebox{{+1.00pt}}{{{{\\tiny{{{{\\texttt{{cc}}}}}}}}}}}}}}}}{s}\\;}}",
        "",
        f"\\newcommand{{\\med}}{{\\raise.5ex\\hbox{{{s}\\scriptstyle 1{s}}}\\kern-.15em/\\kern-.09em\\lower.25ex\\hbox{{{s}\\scriptstyle 2{s}}}}}",
        f"\\newcommand{{\\met}}{{\\raise.5ex\\hbox{{{s}\\scriptstyle 1{s}}}\\kern-.15em/\\kern-.09em\\lower.25ex\\hbox{{{s}\\scriptstyle 2{s}}}}}",
        "",
        "\\begin{document}",
        "",
        "\\enlargethispage{+0.00em}",
        "",
        f"\\addcontentsline{{toc}}{{section}}{{\\myTitleA}}",
        "",
        "\\begin{center}",
        "",
        f"{{\\LARGE \\myTitleB}}"
    ])
    
    if portada_datos.get("author"):
        lineas.extend(["", "\\vek", "", f"{{\\large \\myName}}"])
        
    tiene_bloque_small = any(portada_datos.get(k) for k in ["license", "orcid", "year", "local", "country"])
    if tiene_bloque_small:
        lineas.extend(["", "\\vek", "", "\\small"])
        
        if portada_datos.get("license"):
            lineas.extend(["", "\\myLicense"])
            
        linea_ubicacion = []
        if portada_datos.get("orcid"):
            linea_ubicacion.append(
              f"\\href{{\\myOrcid}}{{\\scriptsize{{ORCID}}}}"
          )
        if portada_datos.get("year") or portada_datos.get("local"):
            if linea_ubicacion:
                linea_ubicacion.append("\\S \\")
            partes_fecha_lugar = []
            if portada_datos.get("year"):
                partes_fecha_lugar.append(f"(\\myYear)")
            if portada_datos.get("local"):
                partes_fecha_lugar.append(f"\\myLocal")
            linea_ubicacion.append(" ".join(partes_fecha_lugar))
            
        if linea_ubicacion:
            lineas.extend(["", "\\vet", "", " ".join(linea_ubicacion)])
            
        if portada_datos.get("country"):
            lineas.extend(["", "\\vet", "", "\\myCountry"])
            
    if abstract_tex or keywords_tex:
        lineas.extend(["", "\\bigskip \\bigskip", ""])
        contenido_parbox = "\\myAbstract"
        if keywords_tex:
            salto_kw = "\\vspace{+0.45em}\\\\" if abstract_tex else ""
            contenido_parbox += f"{salto_kw}{{\\footnotesize \\myKeywords}}"
        lineas.append(f"\\parbox{{127.00mm}}{{{contenido_parbox}}}")
        
    lineas.extend([
        "",
        "\\end{center}",
        "",
        "\\normalsize",
        ""
    ])
    return "\n".join(lineas)


# ==============================================================================
# 5. EXTRACCIÓN DE METADATOS (<HEAD>), PORTADA (<BODY>) Y CONVERSIÓN
# ==============================================================================
meta_datos = {}
head_tag = soup.find('head')
if head_tag:
    title_head = head_tag.find('title')
    if title_head:
        meta_datos["title"] = escapar_latex_seguro(title_head.get_text(" ", strip=True))
    for meta_name in ["author", "description", "keywords"]:
        m_tag = head_tag.find('meta', attrs={'name': re.compile(f'^{meta_name}$', re.IGNORECASE)})
        if m_tag and m_tag.get('content'):
            meta_datos[meta_name] = escapar_latex_seguro(m_tag['content'].strip())

body_tag = soup.find('body') or soup
portada_datos = {}

def extraer_y_marcar(id_html, modo_latex=False):
    nodo = body_tag.find(id=id_html)
    if not nodo:
        return ""
    if modo_latex:
        if len(nodo.find_all(recursive=False)) == 1 and nodo.find('small'):
            inner = nodo.find('small')
            valor = "".join(html_a_latex(h) for h in inner.children).strip()
        else:
            valor = "".join(html_a_latex(h) for h in nodo.children).strip()
    else:
        valor = escapar_latex_seguro(nodo.get_text(" ", strip=True))
        
    nodos_portada_usados.add(id(nodo))
    padre = nodo.parent
    if padre and padre.name == 'p':
        ids_hijos = {h.get('id') for h in padre.find_all(id=True)}
        if ids_hijos.issubset({'myOrcid', 'myYear', 'myLocal', 'myLicense', 'myCountry'}):
            nodos_portada_usados.add(id(padre))
    return valor

nodo_titulo = body_tag.find(id='myTitle') or body_tag.find('h1')
if nodo_titulo:
    portada_datos["title"] = escapar_latex_seguro(nodo_titulo.get_text(" ", strip=True))
    nodos_portada_usados.add(id(nodo_titulo))
else:
    portada_datos["title"] = meta_datos.get("title", "Título del Documento")

portada_datos["author"] = extraer_y_marcar("myName") or meta_datos.get("author", "")
portada_datos["license"] = extraer_y_marcar("myLicense")
portada_datos["year"] = extraer_y_marcar("myYear")
portada_datos["local"] = extraer_y_marcar("myLocal")
portada_datos["country"] = extraer_y_marcar("myCountry")

nodo_orcid = body_tag.find(id='myOrcid')
if nodo_orcid:
    if nodo_orcid.name == 'a' and nodo_orcid.get('href'):
        portada_datos["orcid"] = nodo_orcid['href'].strip()
    else:
        a_interno = nodo_orcid.find('a', href=True)
        portada_datos["orcid"] = a_interno['href'].strip() if a_interno else nodo_orcid.get_text(" ", strip=True)
    nodos_portada_usados.add(id(nodo_orcid))
    if nodo_orcid.parent and nodo_orcid.parent.name == 'p':
        ids_hijos = {h.get('id') for h in nodo_orcid.parent.find_all(id=True)}
        if ids_hijos.issubset({'myOrcid', 'myYear', 'myLocal', 'myLicense', 'myCountry'}):
            nodos_portada_usados.add(id(nodo_orcid.parent))

portada_datos["abstract"] = extraer_y_marcar("myAbstract", modo_latex=True)
portada_datos["keywords"] = extraer_y_marcar("myKeywords", modo_latex=True)

tras_encabezado = False
cuerpo_latex = html_a_latex(body_tag)
cuerpo_latex = re.sub(r'\n{3,}', '\n\n', cuerpo_latex).strip()

preambulo = construir_preambulo(idioma_activo, meta_datos, portada_datos)
codigo_final = f"{preambulo}\n{cuerpo_latex}\n\n\\end{{document}}\n"

id_azar = random.randint(100000, 999999)
nombre_salida = f"{nombre_base}-{id_azar}.tex"
# nombre_salida = f"{nombre_base}.tex"

if carpeta_salida == ".":
    ruta_completa_salida = nombre_salida
else:
    ruta_completa_salida = os.path.join(carpeta_salida, nombre_salida)

with open(ruta_completa_salida, "w", encoding="utf-8") as f:
    f.write(codigo_final)

print(f"¡Conversión exitosa! [Idioma detectado: {idioma_activo} | Codificación: UTF-8]")
print(f"Archivo guardado como: {ruta_completa_salida}")

if EN_COLAB:
    print("Iniciando descarga automática...")
    time.sleep(0.5)
    colab_files.download(ruta_completa_salida)

