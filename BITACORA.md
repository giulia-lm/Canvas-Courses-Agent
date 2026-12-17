# Bitácora del proyecto

## Lo que hice, en orden
1. Instalé dependencias y Docker en WSL (`get-docker.sh`) y agregué mi usuario al grupo `docker`.
2. Cloné `canvas-lms` en `~/canvas-lab/canvas`, creé el grupo `docker-instructure` y ejecuté `docker_dev_setup.sh`.
3. Edité `docker-compose.override.yml` (respaldo en `.bak`) y levanté Canvas.
4. Ejecuté `crear_curso.py temario.json` contra la API de Canvas.
5. Levanté n8n en `~/n8n-lab` con Docker Compose.
6. Junté todo en `~/proyecto-canvas-ia`.
7. Moví `ENCRYPTION_KEY` a `canvas/.env`.
8. Configuré Git, hice commit y push a GitHub (`giulia-lm/Canvas-Courses-Agent`).

## Errores en comandos y correcciones
| Comando | Problema | Corrección |
|---|---|---|
| `sudo usermod -aG docker $giu` | `$giu` está vacía | usar `$USER` |
| `Copy-Item ... .n8n` | Es PowerShell, no funciona en bash | ejecutarlo en PowerShell |
| `cd ~/proyecto-canvas-ia/{canvas,n8n,...}` | `cd` acepta una sola carpeta | entrar a una a la vez |

## Otros errores (completar)
| Fecha | Qué hacía | Mensaje de error | Causa | Solución |
|---|---|---|---|---|
| | | | | |

## Decisiones y cambios (completar)
- Qué cambié en `docker-compose.override.yml` y por qué:
- Qué hacen mis workflows de n8n:
- Siguiente paso:
