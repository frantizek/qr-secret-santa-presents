# Regalos de Navidad con QR

Cada regalo lleva un QR anónimo. El **24 de diciembre** el QR muestra el
nombre de la persona a quien va dirigido; antes de esa fecha el nombre es
secreto para todos.

## Cómo funciona

1. `people.json` (local, nunca se sube) tiene nombre y forma decorativa de
   cada persona.
2. El QR solo contiene una URL con un código: `.../p/?c=AB7KQ`.
3. El sitio publicado **no contiene nombres**.
4. Los nombres viven en el secreto `PERSONAS` del repositorio.
5. Un GitHub Action programado (`0 6 24 12 *` = 00:00 del 24 de diciembre en
   Guadalajara) escribe los nombres en `docs/datos/nombres.json` y hace
   commit. GitHub Pages republica solo.
6. Mientras los nombres no existan, cualquier QR muestra
   "Todavía no es Navidad".

> Requisito: GitHub Pages en un repositorio público (plan gratuito). Los
> nombres nunca se publican antes de tiempo porque no están en el repo.

## Uso rápido

```powershell
uv sync
Copy-Item people.ejemplo.json people.json   # edita los nombres
uv run qr-navidad generar                   # QR + PDF + docs/
uv run qr-navidad publicar                  # crea repo, secreto y Pages
```

Al publicar se imprime la URL real. Los QR de `output/` y el PDF
`output/etiquetas.pdf` ya apuntan a ella.

### people.json

```json
[
  { "nombre": "Ana", "formas": ["arbol"] },
  { "nombre": "Beto", "formas": ["galleta", "caramelo"] },
  { "nombre": "Carla" }
]
```

- `codigo` se genera automáticamente si falta (5 caracteres, sin 0/O/1/I).
- `formas` acepta una o varias claves de `formas.py`; si falta, se elige una
  al azar.

### Formas disponibles

`arbol`, `estrella`, `campana`, `corazon`, `regalo`, `media`, `esfera`,
`reno`, `gorro`, `vela`, `corona`, `acebo`, `angel`, `copo`, `caramelo`,
`galleta`, `muneco`.

```powershell
uv run qr-navidad demo     # galería de formas y combinaciones
```

## Cómo se mantiene escaneable

- La matriz del QR no se toca: los módulos oscuros siguen siendo oscuros.
- Solo cambia el color: verde dentro de la silueta, rojo fuera.
- Ambos tonos tienen luminosidad casi idéntica, así que los lectores los
  binarizan como "negro".
- Los módulos claros dentro de la silueta llevan un tinte crema suave.

## Imprimir

`output/etiquetas.pdf` trae hojas A4 con 12 etiquetas (3×4), líneas punteadas
para recortar, código y forma. **No incluye nombres.**

## Probar la revelación sin esperar

En GitHub: *Actions → Revelar regalos → Run workflow*. Escribe los nombres y
publica; úsalo solo cuando quieras probar. Antes del 24 puedes probar el sitio
localmente abriendo `docs/index.html` (el QR debe apuntar a la URL real para
funcionar en el teléfono).

## Reimpresión

Modificar `people.json` y volver a ejecutar `publicar` rehace los QR (los
códigos ya asignados se conservan). Si `docs/datos/nombres.json` ya fue
revelado, no se borra.
