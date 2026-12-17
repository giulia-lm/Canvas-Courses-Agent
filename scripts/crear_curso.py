#!/usr/bin/env python3
"""Crea un curso en Canvas a partir de un temario en JSON.

Uso:
    export CANVAS_TOKEN=...            # tu token de API (no lo escribas en este archivo)
    python3 crear_curso.py temario.json

Variables opcionales:
    CANVAS_URL         (por defecto http://localhost:3000)
    CANVAS_ACCOUNT_ID  (por defecto 1, la cuenta raiz)

Solo usa la biblioteca estandar de Python: no hay que instalar nada.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = os.environ.get("CANVAS_URL", "http://localhost:3000").rstrip("/")
TOKEN = os.environ.get("CANVAS_TOKEN")
ACCOUNT_ID = os.environ.get("CANVAS_ACCOUNT_ID", "1")


def api(method, path, campos):
    """Envia una peticion a la API de Canvas y devuelve la respuesta como dict.

    `campos` es una lista de tuplas (nombre, valor), que es como Canvas espera
    los parametros (por ejemplo "course[name]").
    """
    url = f"{BASE_URL}/api/v1{path}"
    datos = urllib.parse.urlencode(campos).encode("utf-8")
    peticion = urllib.request.Request(
        url,
        data=datos,
        method=method,
        headers={"Authorization": f"Bearer {TOKEN}"},
    )
    try:
        with urllib.request.urlopen(peticion) as respuesta:
            return json.load(respuesta)
    except urllib.error.HTTPError as e:
        sys.exit(f"Error {e.code} en {method} {path}:\n{e.read().decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"No se pudo conectar a {BASE_URL}: {e.reason}")


def crear_elemento(curso_id, modulo_id, elemento):
    """Crea una pagina o una tarea y la agrega al modulo."""
    tipo = elemento["tipo"]
    titulo = elemento["titulo"]

    if tipo == "pagina":
        pagina = api("POST", f"/courses/{curso_id}/pages", [
            ("wiki_page[title]", titulo),
            ("wiki_page[body]", elemento["contenido"]),
            ("wiki_page[published]", "true"),
        ])
        api("POST", f"/courses/{curso_id}/modules/{modulo_id}/items", [
            ("module_item[type]", "Page"),
            ("module_item[page_url]", pagina["url"]),
            ("module_item[title]", titulo),
        ])
    elif tipo == "tarea":
        tarea = api("POST", f"/courses/{curso_id}/assignments", [
            ("assignment[name]", titulo),
            ("assignment[description]", elemento["descripcion"]),
            ("assignment[points_possible]", elemento.get("puntos", 10)),
            ("assignment[submission_types][]", "online_text_entry"),
            ("assignment[published]", "true"),
        ])
        api("POST", f"/courses/{curso_id}/modules/{modulo_id}/items", [
            ("module_item[type]", "Assignment"),
            ("module_item[content_id]", tarea["id"]),
            ("module_item[title]", titulo),
        ])
    else:
        sys.exit(f"Tipo de elemento desconocido: {tipo!r} (usa 'pagina' o 'tarea')")

    print(f"    + {tipo}: {titulo}")


def main():
    if not TOKEN:
        sys.exit("Falta la variable CANVAS_TOKEN. Ejecuta primero:\n"
                 '  read -s -p "Token: " CANVAS_TOKEN; export CANVAS_TOKEN; echo')
    if len(sys.argv) != 2:
        sys.exit("Uso: python3 crear_curso.py temario.json")

    with open(sys.argv[1], encoding="utf-8") as f:
        temario = json.load(f)

    datos_curso = temario["curso"]
    curso = api("POST", f"/accounts/{ACCOUNT_ID}/courses", [
        ("course[name]", datos_curso["nombre"]),
        ("course[course_code]", datos_curso["codigo"]),
    ])
    curso_id = curso["id"]
    print(f"Curso creado: {curso['name']} (id {curso_id})")

    for posicion, datos_modulo in enumerate(temario["modulos"], start=1):
        modulo = api("POST", f"/courses/{curso_id}/modules", [
            ("module[name]", datos_modulo["nombre"]),
            ("module[position]", posicion),
        ])
        print(f"  Modulo {posicion}: {datos_modulo['nombre']}")
        for elemento in datos_modulo.get("elementos", []):
            crear_elemento(curso_id, modulo["id"], elemento)

    print(f"\nListo. Abre: {BASE_URL}/courses/{curso_id}")
    print("El curso y los modulos quedan sin publicar: revisalos y publicalos desde Canvas.")


if __name__ == "__main__":
    main()
