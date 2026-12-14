# Regalos de Navidad con QR

Cada regalo lleva un QR anónimo. El **24 de diciembre**, al escanearlo, muestra
el nombre de la persona a quien va dirigido. Antes de esa fecha el nombre es
secreto, incluso para quien escanee el QR.

- Una persona (un regalo) = un código único = un QR.
- El QR solo contiene una URL con el código, nunca el nombre.
- El sitio publicado tampoco contiene nombres hasta el día de la revelación.

## Requisitos

- [uv](https://docs.astral.sh/uv/) (instala Python 3.12 solo).
- `git` y [GitHub CLI](https://cli.github.com/) (`gh`) autenticado con
  `gh auth login`.
- Una cuenta de GitHub. El repositorio debe ser **público**: GitHub Pages
  gratis no funciona en repositorios privados.

Los comandos de abajo son para PowerShell (Windows). En macOS/Linux cambia
`Copy-Item` por `cp`.

## Instalación

```powershell
uv sync
Copy-Item people.ejemplo.json people.json   # luego edita people.json
```

## 1. Elegir personas

Edita `people.json` (es local y nunca se sube al repositorio):

```json
[
  { "nombre": "Ana", "formas": ["arbol"] },
  { "nombre": "Beto", "formas": ["galleta", "caramelo"] },
  { "nombre": "Carla" }
]
```

- `nombre`: lo que se verá el 24 de diciembre.
- `formas`: una o varias formas navideñas para el dibujo del QR (opcional; si
  falta se elige una al azar). Ver [Formas](#formas).
- `codigo`: se agrega automáticamente (5 caracteres, sin 0/O ni 1/I). No lo
  cambies después de imprimir los QR.

Hay una fila por regalo. Si dos regalos son para la misma persona, usa una sola
fila y pega el mismo QR en ambos.

## 2. Probar en local (sin publicar)

Genera los QR y el sitio apuntando a tu computadora:

```powershell
uv run qr-navidad generar --base-url http://localhost:8000
uv run qr-navidad servir
```

`servir` deja el sitio en `http://localhost:8000` y muestra la URL de cada
código. Ábrela en el navegador: antes de la revelación dice
«Todavía no es Navidad».

Para simular el 24 de diciembre **solo en tu computadora**:

```powershell
uv run qr-navidad simular
```

Recarga la página y verás el nombre. Para volver al estado secreto:

```powershell
uv run qr-navidad simular --ocultar
```

### Probar con el teléfono

1. Averigua la IP local de tu PC con `ipconfig` (por ejemplo
   `192.168.1.50`).
2. Genera los QR con esa IP (tu teléfono debe estar en la misma red Wi-Fi):

   ```powershell
   uv run qr-navidad generar --base-url http://192.168.1.50:8000
   uv run qr-navidad servir
   ```

3. Abre o escanea `output/qr_XXXXX.png` con el teléfono. Si Windows pregunta,
   permite que Python use la red.
4. Repite `simular` / `simular --ocultar` para ver ambos estados.

Los QR generados así apuntan a tu red local y **no sirven para los regalos
finales**: al publicar se regeneran con la URL real de GitHub Pages.

Todo lo generado queda en:

- `output/qr_<CODIGO>.png`: un QR por persona.
- `output/etiquetas.pdf`: hoja A4 lista para imprimir (sin nombres).
- `docs/`: el sitio que se publica.

## 3. Publicar

```powershell
uv run qr-navidad publicar
```

Esto hace todo:

1. Calcula la URL de GitHub Pages y **regenera los QR y el PDF** con esa URL.
2. Crea el repositorio público `qr-secret-santa-presents` si no existe.
3. Sube el sitio (`docs/`) y los workflows.
4. Guarda los nombres en el secreto `PERSONAS` del repositorio (nunca en el
   código).
5. Activa GitHub Pages publicando con GitHub Actions.
6. Imprime la URL del sitio y un ejemplo.

Opciones: `--repo NOMBRE` y `--owner USUARIO` si quieres otro nombre o una
organización.

> `people.json`, `output/` y `output/_personas.json` están en `.gitignore`.
> Los nombres solo viajan al secreto de GitHub.

## 4. Imprimir y pegar

Imprime `output/etiquetas.pdf`:

- Tamaño A4, **escala 100 %** (no «ajustar a la página»).
- 12 etiquetas por hoja (3×4) con líneas punteadas para recortar.
- Cada etiqueta trae el QR, el código y la forma; **no trae nombres**.

Recorta, pega un QR en cada regalo y guarda la relación código → persona en
`people.json` (o en `output/_personas.json`). No publiques esa relación.

## 5. El día de la revelación

El workflow `.github/workflows/revelar.yml` está programado para el
**24 de diciembre a las 06:00 UTC = 00:00 en Guadalajara** (UTC−6, sin horario
de verano). Ese día:

1. Lee los nombres del secreto `PERSONAS`.
2. Escribe `docs/datos/nombres.json`.
3. Hace commit y despliega el sitio en la misma ejecución.

Antes de eso, cualquier QR muestra «Todavía no es Navidad». Después, cada QR
muestra únicamente el nombre que le corresponde.

### Probar la revelación sin publicar nombres

No ejecutes **Actions → Revelar regalos → Run workflow** antes del 24: el
repositorio es público y los nombres quedarían en el historial de git, aunque
después hagas otro commit para ocultarlos. Un commit de reversión no borra el
historial.

Para probar el comportamiento usa solo el modo local:

```powershell
uv run qr-navidad simular
uv run qr-navidad simular --ocultar
```

La revelación real la hace el workflow programado el 24 de diciembre. Si alguna
vez se publicaron nombres por error, trátalo como una filtración: no basta con
volver a dejar `nombres.json` vacío.

## Formas

Disponibles: `arbol`, `estrella`, `campana`, `corazon`, `regalo`, `media`,
`esfera`, `reno`, `gorro`, `vela`, `corona`, `acebo`, `angel`, `copo`,
`caramelo`, `galleta`, `muneco`.

Se pueden combinar en `people.json`: `"formas": ["arbol", "estrella"]`. Para
ver una galería con todas y varias mezclas:

```powershell
uv run qr-navidad demo
```

## Cómo se mantiene escaneable

- La matriz del QR no se modifica: los módulos oscuros siguen siendo oscuros.
- Solo cambia el color: verde dentro de la silueta, rojo fuera.
- Ambos tonos tienen luminosidad casi idéntica, así que los lectores los
  interpretan como «negro».
- Los módulos claros dentro de la silueta llevan un tinte crema suave.
- Siempre hay un margen blanco de 4 módulos (zona de silencio).

## Reimprimir o cambiar personas

Edita `people.json` y ejecuta otra vez:

```powershell
uv run qr-navidad publicar
```

- Los códigos ya asignados se conservan (los QR viejos siguen sirviendo).
- Las personas nuevas reciben código y QR nuevos; imprime solo sus etiquetas.
- Si el sitio ya fue revelado, `nombres.json` no se borra al republicar.

## Si algo falla

- **«No encuentro people.json»**: copia `people.ejemplo.json` a `people.json`.
- **Un QR no escanea**: imprime al 100 %, con buen tamaño (unos 4–5 cm), papel
  mate y buena luz; evita plastificar con brillo.
- **El sitio sigue sin nombres tras una revelación manual**: espera uno o dos
  minutos y revisa *Actions* (los workflows `Revelar regalos` y
  `Publicar sitio`). El navegador puede tardar por caché; recarga.
- **Pages no publica**: revisa *Settings → Pages*; debe estar en
  *Source: GitHub Actions*.
