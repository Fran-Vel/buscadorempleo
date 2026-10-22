import time
import pandas as pd
import unicodedata
import subprocess
import re

from datetime import datetime
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager

from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Limpieza de consola
subprocess.run("cls", shell=True)
ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print("Iniciando proceso...")
print(ahora)

# ---------------------------------------------------------
# NORMALIZACIÓN
# ---------------------------------------------------------
def normalizar(texto):
    if not isinstance(texto, str):
        return ""
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").lower().strip()


# ---------------------------------------------------------
# DRIVER EDGE OPTIMIZADO
# ---------------------------------------------------------
def get_edge_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-extensions")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
    )
    service = Service(EdgeChromiumDriverManager().install())
    driver = webdriver.Edge(service=service, options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

# ---------------------------------------------------------
# SCROLL DINÁMICO
# ---------------------------------------------------------
def scroll_page(driver, max_scrolls=40):
    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(max_scrolls):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1.2)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

# ---------------------------------------------------------
# CATEGORÍAS Y SUBCATEGORÍAS
# ---------------------------------------------------------

categorias_orden = [
    "Trabajo Social / Intervencion Social", "Enfermeria", "Recursos Humanos",
    "Psicología", "Fonoaudiologia", "Kinesiologia", "Terapeuta Ocupacional",
    "Cuidadores", "Educacion", "Parvularia", "Administracion", "Diseno",
    "Teatro", "Comercial / Ventas", "Comercio exterior", "Legal",
    "Industria / Tecnica", "Gastronomia", "Practicas", "Cosmetología",
    "Part-Time", "Ingenieria", "Banca", "Otras"
]

keyword_patterns = {
    "Trabajo Social / Intervencion Social": ["trabajador", "trabajadora", "trabajador social", "trabajadora social", "asistente social", "intervencion", "intervención", "intervencion territorial", "intervención territorial", "Trabajador(a) Social"],
    "Enfermeria": ["enfermero", "enfermera", "tens", "paramedico", "hospitalizacion domiciliaria", "atencion domiciliaria", "Enfermería", "Enfermeria", "Esterilización" , "Enfermeros/as"],
    "Ingenieria": ["ingeniero", "ingeniera", "civil", "industrial"],
    "Psicología": ["psicologo", "psicologa", "sicologo", "sicologa"],
    "Fonoaudiologia": ["fonoaudiologo", "fonoaudiologa"],
    "Kinesiologia": ["kinesiologo", "kinesiologa", "ergonomo", "Ergónomo"],
    "Terapeuta Ocupacional": ["terapeuta ocupacional"],
    "Cuidadores": ["cuidador", "cuidadora", "adulto mayor"],
    "Educacion": ["profesor", "profesora", "docente", "Diferencial", "Educador", "Educadora", "Educador(a)"],
    "Parvularia": ["parvularia", "parvulo", "Párvulos"],
    "Banca": ["banco", "ejecutivo de cuentas"],
    "Administracion": ["administrativo", "administrativa", "analista", "secretaria"],
    "Recursos Humanos": ["rrhh", "recursos humanos", "seleccion", "reclutamiento", "Atracción de Talentos", "Reclutador" ],
    "Diseno": ["disenador", "disenadora", "grafico", "web", "Diseñador grafico"],
    "Teatro": ["actor", "actriz", "teatro"],
    "Comercial / Ventas": ["Comercial", "vendedor", "vendedora", "ejecutivo", "ejecutiva", "Asistente de Tienda", "Asistente de Ventas", "Asistente Comercial", "Asistente de Negocios", "KAM", "Cajero", "Cajera", "Promotor", "Promotora", "Asesor", "Asesora", "Asistente de Ventas", "Asistente Comercial", "Asistente de Negocios", "Coordinador Comercial"],
    "Comercio exterior": ["comercio exterior", "import", "export", "aduanas"],
    "Legal": ["abogado", "abogada", "juridico"],
    "Gastronomia": ["chef", "cocinero", "cocinera", "cocina", "panadero", "Sushi", "susher", "casino", "catering", "gastronomia", "gastronomía", "cocina", "cocinero", "cocinera", "chef", "sushi", "susher", "panadero", "pastelero"],
    "Practicas": ["practica", "practicante", "pasante"],
    "Cosmetología": ["cosmetologo", "cosmetologa", "estilista"],
    "Part-Time": ["part time", "media jornada", "freelance"],
    "Industria / Tecnica": ["mecanico", "operador", "Inspección", "soldador", "carpintero", "multitareas", "localizador", "uav", "piloto", "Maestro Eléctrico", "Maestro Hojalatero", "Maestro Liniero", "Maestro Mayor Obras Civiles", "Maestro Primera Eléctrico", "Maestro Primera en Obras Civiles y Estructuras", "Maestro albañil", "Maestro de Sushi", "Maestro en Mantención", "Maestro mixto MT BT", "Maestro/a Segunda", "Maestro/a de Obras Civiles", "Maestro HDPE"],
}

subcats = {
    "Trabajo Social / Intervencion Social": {
        "intervencion familiar y comunitaria": [
            "prm", "ppf", "pie", "aft", "pad", "opd",
            "intervencion territorial", "intervención territorial"
        ],
        "salud y trabajo social clinico": [
            "hospitalizacion domiciliaria", "atencion domiciliaria",
            "cuidadoras", "psicosocial"
        ],
        "educacion y experiencias formativas": [
            "visitas educativas", "experiencias educativas", "coordinador de visitas"
        ],
        "administrativo y gestion social": [
            "reclutador", "asistente de intervencion", "coordinador", "gestion"
        ],
        "general": []
    },
    "Psicología": {
        "clinica": ["clinica", "consulta", "pacientes"],
        "organizacional": ["organizacional", "seleccion", "reclutamiento"],
        "residencia": ["residencia", "hogar"],
        "infanto juvenil": ["infanto", "juvenil"],
        "educacional": ["educacional", "pie"],
        "comunitario": ["comunitario", "territorio"]
    },
    "Enfermeria": {
        "domiciliaria": ["domicilio"],
        "pediatria": ["pediatrico", "pediatria"],
        "faena": ["faena", "minera"],
        "clinica": ["clinica", "hospital"]
    },
    "Recursos Humanos": {
        "seleccion": ["seleccion", "reclutamiento"],
        "capacitacion": ["capacitacion", "formacion"]
    },
    "Administracion": {
        "atencion": ["atencion", "servicio al cliente"],
        "logistica": ["bodega", "logistica"],
        "operativo": ["mantenimiento", "facturacion", "proveedores", "coordinador"]
    },
    "Educacion": {
        "profesor": ["profesor", "profesora", "docente"],
        "Integracion escolar": ["pie", "integracion escolar"],
        "general": []
    },
    "Parvularia": {
        "parvularia": ["parvularia", "parvulo"]
    },
    "Practicas": {
        "administracion": ["administracion", "administrativo"],
        "educacion": ["profesor", "docente", "parvularia"],
        "salud": ["enfermeria", "psicologia"],
        "comercio exterior": ["comercio exterior", "aduanas"],
        "tecnica": ["tecnico", "mecanico"],
        "general": []
    }
}

# ---------------------------------------------------------
# DETECTORES
# ---------------------------------------------------------
def detectar_keyword(titulo):
    t = normalizar(titulo)
    t = t.replace("/", " ").replace("-", " ")
    t = re.sub(r"\s+", " ", t)

    patrones_practicas = ["practica", "practicas", "practicante", "pasante"]
    for p in patrones_practicas:
        if p in t:
            return "Practicas"

    regex_rules = [
        (r"carpinter", "Industria / Tecnica"),
        (r"soldador", "Industria / Tecnica"),
        (r"multitareas", "Industria / Tecnica"),
        (r"localizador", "Industria / Tecnica"),
        (r"uav|piloto", "Industria / Tecnica"),
        (r"susher", "Gastronomia"),
        (r"casino", "Gastronomia"),
        (r"cocina", "Gastronomia"),
        (r"crew|mcdonald", "Part-Time"),
        (r"aseo mcdonald", "Part-Time"),
        (r"bus", "Part-Time"),
        (r"digitador|digitadora", "Administracion"),
        (r"marketing", "Administracion"),
        (r"community manager", "Administracion"),
        (r"soporte", "Administracion"),
        (r"sistemas", "Administracion"),
        (r"trato directo", "Cuidadores"),
        (r"residencia", "Cuidadores"),
        (r"educador|educadora", "Cuidadores"),
        (r"cuidado ninos", "Cuidadores"),
        (r"pastoral", "Educacion"),
        (r"ergonom", "Ingenieria"),
    ]

    for pattern, cat in regex_rules:
        if re.search(pattern, t):
            return cat

    for cat, patrones in keyword_patterns.items():
        for p in patrones:
            if re.search(rf"\b{re.escape(normalizar(p))}\b", t):
                return cat

    return "Otras"

def detectar_subcategoria(titulo, categoria):
    t = normalizar(titulo)
    if categoria not in subcats:
        return "General"
    for subcat, patrones in subcats[categoria].items():
        for p in patrones:
            if normalizar(p) in t:
                return subcat.capitalize()
    return "General"

# ---------------------------------------------------------
# SELECTORES MÚLTIPLES
# ---------------------------------------------------------
def get_title_and_link(job):
    selectors = [
        "h2 a",
        "a.js-o-link",
        "a.fc_base[href]"
    ]

    for sel in selectors:
        try:
            elem = job.find_element(By.CSS_SELECTOR, sel)
            titulo = elem.text.strip()
            titulo = re.sub(r"\s+", " ", titulo)
            titulo = titulo.replace("\n", " ").strip()
            link = elem.get_attribute("href")
            return titulo, link
        except:
            continue

    return None, None

# ---------------------------------------------------------
# SCRAPER COMPUTRABAJO
# ---------------------------------------------------------
def scrape_computrabajo(driver, keyword):
    ofertas = []
    kw = keyword.replace(" ", "-")
    url = f"https://www.computrabajo.cl/trabajo-de-{kw}"
    print(f"\n🔎 Buscando: {keyword} → {url}")

    driver.get(url)

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article[data-id]"))
        )
    except:
        print(f"⚠️ No se cargaron resultados para {keyword}")
        return ofertas

    scroll_page(driver)

    jobs = driver.find_elements(By.CSS_SELECTOR, "article[data-id]")
    print(f"   → {len(jobs)} ofertas detectadas")

    for job in jobs:
        titulo, link = get_title_and_link(job)
        if not titulo:
            continue

        empresa = ""
        ubicacion = ""
        fecha = ""

        try:
            empresa = job.find_element(By.CSS_SELECTOR, "a.fc_base").text
        except:
            pass

        try:
            ubicacion = job.find_element(By.CSS_SELECTOR, "p.fs16").text
        except:
            pass

        try:
            fecha = job.find_element(By.CSS_SELECTOR, "span.tag-base").text
        except:
            pass

        categoria = detectar_keyword(titulo)
        
        ofertas.append({
            "titulo": titulo,
            "empresa": empresa,
            "ubicacion": ubicacion,
            "fecha_publicacion": fecha,
            "link": link,
            "categoria": categoria,
            "subcategoria": detectar_subcategoria(titulo, categoria),
            "fecha_extraccion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    return ofertas

# ---------------------------------------------------------
# EJECUCIÓN PRINCIPAL
# ---------------------------------------------------------
driver = get_edge_driver()
todas = []

keywords = [
    "asistente social", "trabajador social", "enfermera", "enfermero", "psicologo",
    "psicologa", "parvularia", "administrativo", "administrativa", "comercio exterior",
    "teatro", "disenador grafico", "disenadora grafica", "vendedor", "vendedora",
    "analista", "abogado", "cuidador", "cuidadora", "profesor", "profesora",
    "fonoaudiologo", "fonoaudiologa", "cocina", "Terapeuta Ocupacional",
    "part time", "media jornada", "freelance"
]

keywords_norm = list({normalizar(k) for k in keywords})

for kw in keywords_norm:
    todas.extend(scrape_computrabajo(driver, kw))

driver.quit()

# ---------------------------------------------------------
# EXPORTACIÓN TXT
# ---------------------------------------------------------
df = pd.DataFrame(todas)
df.drop_duplicates(subset=["titulo", "empresa", "ubicacion"], inplace=True)

hoy = datetime.now().strftime("%Y-%m-%d")
txt_path = fr"C:\Users\cfjve\OneDrive\09_Proyectos\Buscador de empleo\Resultados\computrabajo_{hoy}.txt"

df_wsp = df.copy()
df_wsp["wsp_line"] = (
    df_wsp["titulo"] + " — " +
    df_wsp["empresa"] + " — " +
    df_wsp["fecha_publicacion"] + " — " +
    df_wsp["link"]
)

with open(txt_path, "w", encoding="utf-8") as f:
    f.write(f"📌 *Resumen diario de ofertas – {hoy}*\n")
    f.write(f"Total: {len(df_wsp)} ofertas\n\n")

    # ================================================
    # DETALLE POR CATEGORÍA → OFERTAS (SIN COMUNA)
    # ================================================
    f.write("\n📊 *Detalle por categoría:*\n")

    for cat in categorias_orden:
        subset_cat = df_wsp[df_wsp["categoria"] == cat]
        if len(subset_cat) == 0:
            continue

        f.write(f"\n📌 *{cat}* ({len(subset_cat)})\n")

        # Ordenar alfabéticamente por título
        subset_sorted = subset_cat.sort_values("titulo")

        for linea in subset_sorted["wsp_line"]:
            f.write("   • " + linea + "\n")

        f.write("\n")