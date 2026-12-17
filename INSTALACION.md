# Instalación (borrador, entorno de pruebas)

> **No usar en producción.** Canvas corre aquí en modo desarrollo. No abras los puertos 3000 ni 5678 a internet.
> Esta guía aún no se ha probado de principio a fin en una máquina limpia.

## Objetivo del proyecto
Que personas expertas suban material (texto, imágenes, video, audio, escaneos) y se genere un curso en Canvas LMS listo para revisión humana y publicación.

## Estado actual
- En pruebas, todavía no es funcional.
- `scripts/crear_curso.py` crea un curso, módulos, páginas y tareas a partir de `temario.json`.
- Pendiente: procesar los archivos de entrada y generar el temario automáticamente.

## Requisitos
- Ubuntu (o WSL2 con Ubuntu), con bastante RAM y disco libre para Canvas.
- Git, curl y Docker con Compose.

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl git acl
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER   # cierra sesión y vuelve a entrar
docker run --rm hello-world
```

## 1. Descargar este proyecto
```bash
git clone https://github.com/giulia-lm/Canvas-Courses-Agent.git ~/proyecto-canvas-ia
```

## 2. Canvas
```bash
mkdir -p ~/canvas-lab && cd ~/canvas-lab
git clone https://github.com/instructure/canvas-lms.git canvas
cd canvas
cp ~/proyecto-canvas-ia/canvas/docker-compose.override.yml .
echo "CANVAS_ENCRYPTION_KEY=$(openssl rand -hex 20)" >> .env   # solo en una instalación nueva

sudo addgroup --gid 9999 docker-instructure
sudo usermod -a -G docker-instructure $USER   # cierra sesión y vuelve a entrar

cd ~/canvas-lab/canvas
./script/docker_dev_setup.sh
docker compose up -d
```

- Usa `>>` para no borrar lo que ya haya en `.env`.
- Si vas a restaurar una base de datos existente, usa **la misma clave** que tenía.
- Guarda qué versión instalaste: `git rev-parse HEAD` → `TODO`

## 3. n8n
```bash
mkdir -p ~/n8n-lab && cp ~/proyecto-canvas-ia/n8n/docker-compose.yml ~/n8n-lab/
cd ~/n8n-lab
docker compose up -d
```

Importar los workflows (si hay archivos en `workflows/`):
```bash
docker compose cp ~/proyecto-canvas-ia/workflows/. n8n:/tmp/workflows
docker compose exec n8n n8n import:workflow --separate --input=/tmp/workflows
```
Las credenciales de n8n se crean de nuevo a mano.

Desde n8n, Canvas se alcanza en `http://host.docker.internal:3000` (por verificar).

## 4. Crear un curso de prueba
En Canvas genera un token (Cuenta > Configuración > Nuevo token de acceso).

```bash
cd ~/proyecto-canvas-ia/scripts
read -s -p "Token: " CANVAS_TOKEN; export CANVAS_TOKEN; echo
python3 crear_curso.py temario.json
```

| Variable | Valor por defecto |
|---|---|
| `CANVAS_TOKEN` | (obligatoria) |
| `CANVAS_URL` | `http://localhost:3000` |
| `CANVAS_ACCOUNT_ID` | `1` |

## Arranque diario
```bash
sudo service docker start
cd ~/canvas-lab/canvas && docker compose up -d
cd ~/n8n-lab && docker compose up -d
```

## Verificación
```bash
docker compose ps           # dentro de cada carpeta
docker compose logs -f web  # en la carpeta de Canvas
```
- Canvas: http://localhost:3000
- n8n: http://localhost:5678

## Acceso a un servidor remoto
Mientras sea de pruebas, usa un túnel SSH desde tu computadora y abre las mismas direcciones `localhost`:
```bash
ssh -L 3000:localhost:3000 -L 5678:localhost:5678 usuario@IP_DEL_SERVIDOR
```

## Pendiente para producción
- [ ] Instalar Canvas en modo producción (proceso distinto)
- [ ] Dominio y HTTPS
- [ ] Contraseñas y claves nuevas
- [ ] Fijar versiones de Canvas y de la imagen de n8n
- [ ] Respaldos de bases de datos, archivos y volúmenes
- [ ] Permisos sobre el material si se usa un modelo de IA externo
