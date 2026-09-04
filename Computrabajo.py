import time
import os
import pandas as pd
import unicodedata
import subprocess
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import re

subprocess.run("cls", shell=True)
ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print("Iniciando proceso...")
print(ahora)

def normalizar(texto):
    """
    normaliza un texto eliminando acentos, convirtiendo a minúsculas y eliminando espacios al inicio y al final.
    """
    if not isinstance(texto, str):
        return ""
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").lower().strip()

def get_edge_driver():
    """Dirver Edge para Selenium con opciones de headless y user-agent personalizado."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
    service = Service(EdgeChromiumDriverManager().install())
    return webdriver.Edge(service=service, options=options)

def scroll_page(driver, times=12):
    """ Función para hacer scroll en la página web para cargar más resultados."""
    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(times):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1.5)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

categorias_orden = [
    "Asistente/Trabajador social",
    "Enfermeria",
    "Recursos Humanos",
    "Psicología",
    "Fonoaudiologia",
    "Kinesiologia",
    "Terapeuta Ocupacional",
    "Cuidadores",
    "Educacion",
    "Administracion",
    "Diseno",
    "Teatro",
    "Comercial / Ventas",
    "Comercio exterior",
    "Legal",
    "Industria / Tecnica",
    "Gastronomia",
    "Practicas",
    "Cosmetología",
    "Part-Time",
    "Ingenieria",
    "Otras"
]

keyword_patterns = {
    "Asistente/Trabajador social": ["asistente social", "trabajador social", "trabajadora social", "trabajador/a social", "trabajadora", "Trabajador(a) Social", "Trabajador/a social"],
    
    "Enfermeria": ["enfermero", "enfermera", "tens", "paramedico","tecnico en enfermeria", "tecnico enfermeria","Tecnicos en Enfermeria", "enfermeros", "enfermeras"], 
    
    "Ingenieria": ["ingeniero", "ingeniera", "Ingenieria", "civil", "industrial", "comercial", "mecanico", "electrico", "electronico", "informatico", "software", "control de gestion", "analista financiero", "business analyst"],

    "Psicología": ["psicologo", "psicologa", "sicologo", "sicologa"], 
    
    "Fonoaudiologia": ["fonoaudiologo", "fonoaudiologa","Fonoaudilogo/a"],
    
    "Kinesiologia": ["kinesiologo", "kinesiologa"], 
    
    "Terapeuta Ocupacional": ["terapeuta ocupacional", "terapeuta", "ocupacional"], 
    
    "Cuidadores": ["cuidador", "cuidadora", "adulto mayor", "cuidador", "cuidadora", "cuidadores", "cuidadoras", "cuidador/a", "atencion domiciliaria"],
    
    "Educacion": ["profesor", "profesora", "docente", "parvularia", "Educador(a)", "Parvulos", "Tecnico en parvulos", "Tecnico en parvularia", "Educacion diferencial", "Integracion escolar", "Educacion especial", "profesor", "docente", "educador", "educadora", "escuela", "trato directo"], 
    
    "Administracion": ["administrativo", "administrativa",  "analista", "secretaria", "Coordinador Comercial", "Asistente de Gerencia", "Asistente de Reclutamiento"], 
    
    "Recursos Humanos": ["rrhh", "recursos humanos", "Asistente de RRHH", "selección", "reclutamiento", "capacitacion",  "formacion", "Asistente de Reclutamiento y Selección", "rrhh", "reclutamiento", "seleccion", "reclutador", "reclutadora"],
    
    "Diseno": ["disenador", "disenadora", "grafico", "web", "diseño", "diseñador", "diseñadora", "diseñador grafico", "diseñadora grafica", "diseñador web", "diseñadora web"],
    
    "Teatro": ["actor", "actriz", "teatro", "Artista escénico"], 
    
    "Comercial / Ventas": ["vendedor", "vendedora", "ejecutivo", "ejecutiva", "televentas", "Asistente Comercial", "Asistente de tienda", "Comercial" , "comercial", "commerce", "Merchandising", "Merchandiser", "Asistente de ventas", "Asistente de ventas y marketing", "Asistente de ventas y atención al cliente", "Vendedor/a", "Vendedora", "Promotor/Vendedor", "Vendedor"], 
    
    "Comercio exterior": ["comercio exterior", "import", "export", "aduanas",  "Analista en comercio Exterior", "Asistente de Comercio Exterior", "Asistente de Comercio Exterior y Aduanas", "Asistente de Comercio Exterior y Logística", "Analista Comercio Exterior", "Analista de comercio exterior", "Analista de comercio exterior", "Analista de comercio exterior y aduanas", "Analista de comercio exterior y logística"],
    
    "Legal": ["abogado", "abogada", "judicial", "juridico", "Abogado/a Comercial", "Abogado/a", "abogado", "abogada", "juridico", "legal"],
      
    "Gastronomia": ["chef", "cocinero", "cocinera", "mozo", "barista", "bartender", "Ayudante de Cocina", "Ayudantes de Cocina", "Maestro de Cocina", "Ayudante Cocina", "Crew", "cocina", "Cocina", "Cocinero(a)", "Cocinero(a)", "Maestro de Cocina", "Maestro de cocina", "sushero", "carnicero"],
    
    "Practicas": ["practica", "practicante", "pasante", "práctica", "Práctica", "Pacticante", "Practicante", "Prácticas", "Prácticas", "Alumno", "Practica:", "Práctica:", "Prácticas:", "Prácticas:"],
    
    "Cosmetología": ["cosmetologo", "cosmetologa", "estilista", "peluquero", "peluquera", "maquillaje", "esteticista", "estetica", "estética", "cosmetología", "cosmetologia"], 
    
    "Part-Time": ["part time", "part-time", "media jornada", "medio tiempo", "20 horas", "30 horas", "fin de semana", "sabado", "domingo", "weekend", "freelance", "temporal"],
    
    "Industria / Tecnica": ["tecnico", "mecanico", "operador", "maestro", "mantencion", "Jornal de Construcción"]}

subcats = {
    "Psicología": {
        "clinica": ["clinica", "consulta", "pacientes","tecnico en enfermeria"],
        "organizacional": ["organizacional", "seleccion", "reclutamiento"],
        "residencia": ["residencia", "hogar"],
        "infanto juvenil": ["infanto", "juvenil", "ninez"],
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
        "capacitacion": ["capacitacion", "formacion"],
    },
    "Administracion": {
    "atencion": ["atencion", "servicio al cliente"], "logistica": ["bodega", "logistica"], 
    "operativo": ["mantenimiento", "facturacion", "proveedores", "contrato", "flota", "coordinador", "coordinacion", "operaciones", "recepcionista", "administrativo", "administrativa"]
    },
    "Educacion": {
        "profesor": ["profesor", "profesora", "docente"],
        "parvularia": ["parvularia", "parvulo", "parvulos","tecnico en parvulos", "tecnico parvularia"],
        "Integracion escolar": ["pie", "integracion escolar", "educacion diferencial"],
        "general": []  # opcional
    },
    "Practicas": {
        "administracion": ["administracion", "administrativo", "oficina"],
        "educacion": ["profesor", "docente", "parvularia"],
        "salud": ["enfermeria", "psicologia", "fonoaudiologia", "kinesiologia"],
        "comercio exterior": ["comercio exterior", "aduanas", "import", "export"],
        "tecnica": ["tecnico", "mecanico", "operador"],
        "general": []  # opcional
    },
}

def detectar_keyword(titulo):
    """Detectores de categoría y subcategoría basados en palabras clave."""
    t = normalizar(titulo)

    t = t.replace("/", " ")
    t = t.replace("-", " ")
    t = re.sub(r"\s+", " ", t)

    # PRIORIDAD: si es práctica, se clasifica como Prácticas SIEMPRE
    patrones_practicas = ["practica", "practicas", "practicante", "pasante"]
    for p in patrones_practicas:
        if p in t:
            return "Practicas"

    # Si no es práctica, sigue el flujo normal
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

def scrape_computrabajo(driver, keyword):
    ofertas = []
    kw = keyword.replace(" ", "-")
    url = f"https://www.computrabajo.cl/trabajo-de-{kw}"
    driver.get(url)
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article[data-id]"))
        )
    except:
        print(f"No se cargaron resultados para {keyword}")
        return ofertas
    scroll_page(driver)
    jobs = driver.find_elements(By.CSS_SELECTOR, "article[data-id]")
    for job in jobs:
        try:
            link_elem = job.find_element(By.CSS_SELECTOR, "a.js-o-link")
            titulo = link_elem.text
            link = link_elem.get_attribute("href")
        except:
            continue
        empresa = ""
        ubicacion = ""
        fecha = ""
        elem = job.find_elements(By.CSS_SELECTOR, "a.fc_base")
        if elem:
            empresa = elem[0].text
        elem = job.find_elements(By.CSS_SELECTOR, "p.fs16")
        if elem:
            ubicacion = elem[0].text
        elem = job.find_elements(By.CSS_SELECTOR, "span.tag-base")
        if elem:
            fecha = elem[0].text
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

driver = get_edge_driver()
todas = []

keywords = [
    "asistente social", "trabajador social", "enfermera", "enfermero", "psicologo",
    "psicologa", "parvularia", "administrativo", "administrativa", "comercio exterior",
    "teatro", "disenador grafico", "disenadora grafica", "vendedor", "vendedora",
    "analista", "abogado", "cuidador", "cuidadora", "profesor", "profesora",
    "fonoaudiologo", "fonoaudiologa", "cocina", "Terapeuta Ocupacional"
]

keywords.extend([
    "part time",
    "media jornada",
    "freelance"
])

keywords_norm = list({normalizar(k) for k in keywords})

for kw in keywords_norm:
    todas.extend(scrape_computrabajo(driver, kw))

driver.quit()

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
    f.write(f"📌 *Resumen diario de ofertas – {hoy}*\nTotal: {len(df_wsp)} ofertas\n\n")
    f.write("*📊 Resumen por categoría y subcategoría:*\n\n")
    for cat in categorias_orden:
        subset_cat = df_wsp[df_wsp["categoria"] == cat]
        if len(subset_cat) == 0:
            continue
        f.write(f"• *{cat}* ({len(subset_cat)})\n")
        subcats_unicos = subset_cat["subcategoria"].unique()
        for sub in subcats_unicos:
            subset_sub = subset_cat[subset_cat["subcategoria"] == sub]
            f.write(f"   - {sub}: {len(subset_sub)}\n")
        f.write("\n")
    for cat in categorias_orden:
        subset_cat = df_wsp[df_wsp["categoria"] == cat]
        if len(subset_cat) == 0:
            continue
        f.write(f"\n📌 *{cat}* ({len(subset_cat)})\n")
        subcats_unicos = subset_cat["subcategoria"].unique()
        for sub in subcats_unicos:
            subset_sub = subset_cat[subset_cat["subcategoria"] == sub]
            f.write(f"   🔹 {sub} ({len(subset_sub)})\n")
            for linea in subset_sub["wsp_line"]:
                f.write("       • " + linea + "\n")
            f.write("\n")
print(f"📄 Archivo TXT generado: {txt_path}")
ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print(ahora)
print("Proceso finalizado.")   