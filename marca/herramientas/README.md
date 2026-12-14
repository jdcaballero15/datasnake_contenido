# Iconos de herramientas

Los SVG de esta carpeta se incrustan en las portadas como datos locales. Así el
render no depende de que cargue un servicio de iconos durante la corrida.

- `power-query.svg`: [repositorio de iconos de Power BI de Microsoft](https://github.com/microsoft/PowerBI-Icons/blob/main/SVG/Power-Query-Colored.svg).
- Los demás SVG: [Iconify](https://iconify.design/), obtenidos de las colecciones
  `logos`, `devicon`, `thesvg-color`, `simple-icons` y `material-symbols`.

La asociación entre nombres, alias y archivos está en
`src/render/iconos.py`. Para agregar una herramienta, incorporá su SVG y una
entrada en `HERRAMIENTAS`.
