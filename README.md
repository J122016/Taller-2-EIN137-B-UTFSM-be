# Taller-2-EIN137-B-UTFSM-be
_Implementación de CICD de desarrollo y productivo para un proyecto utilizando pipelines de Jenkins integrados con Sonarqube montados en Docker._

## Requerimientos / Manual de instalación:
- Docker
- Idealmente frontend de la aplicación (provee capa visual y generación de datos base), disponible en [J122016/Taller-2-EIN137-B-UTFSM-fe](https://github.com/J122016/Taller-2-EIN137-B-UTFSM-fe)

## Como usar
Para el aplicativo
Con docker, ejecutar:

- Crear imagen (ejemplo tag 1) con: `docker build -t contact-manager-backend:1 .`
- Ejecutar imagen en contenedor (ejemplo puerto 1234) usando: `docker run -d -p 1234:8000 contact-manager-backend:1`

## Como contribuir
Para contribuir existen varias opciones:

1. Realizar un fork para luego modificar lo deseado, desde typos, traducciones hasta optimizaciones y crear un pull request y así poder aceptar o rechazar los cambios a la rama pertinente.

2. Generación de Issues para dar conocimiento de un problema/incidencia detectado o añadir mejoras.

3. Para consultas generales relacionadas no dude en contactar, mail: javier.torresr@sansano.usm.cl

## Licencia
Construido por Javier Torres el 2025 con secciones utilizando Gemini como parte de taller 2 de EIN137-B (Prácticas DevOps e integración continua).

Lanzado para uso libre mediante MIT license, pudiendo utilizar el material con casi cualquier propósito (incluyendo el uso comercial), como condición se aprecia el crédito del material utilizado.