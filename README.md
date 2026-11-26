# ArgentAndroidBuilder

Genera versiones personalizadas (nombre, color de acento y logo) del APK de
Argent/FoxRank, de forma automática con GitHub Actions. Es el equivalente en
Android de lo que el panel web ya hace para iOS ("Crear IPA").

**Estado actual: en pruebas.** Todavía NO está conectado al panel web a
propósito -- primero lo probamos aquí, a mano, hasta que el resultado
convenza. Cuando esté listo, se conecta el panel igual que con el IPA.

## Qué contiene

```
template/FoxRank-template.apk     -> el APK original, sin tocar (la "plantilla")
.github/workflows/web-build-android.yml -> el workflow que arma el APK a pedido
scripts/customize_apk.py          -> aplica nombre/color/logo antes de recompilar
```

## Antes de poder lanzar un build: 2 pasos únicos (una sola vez)

### 1. Agregar los secrets de firma

GitHub no me deja crear "secrets" de un repo por API desde este chat, así
que hazlo tú, es rápido:

1. Entra a `https://github.com/AgusOwner/ArgentAndroidBuilder/settings/secrets/actions`
2. Pulsa **New repository secret** y crea estos 4, uno por uno:

| Nombre | Valor |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | (te lo paso aparte, es largo) |
| `ANDROID_KEYSTORE_PASSWORD` | (te lo paso aparte) |
| `ANDROID_KEY_ALIAS` | `argent` |
| `ANDROID_KEY_PASSWORD` | (el mismo valor que `ANDROID_KEYSTORE_PASSWORD`) |

Esta es la clave con la que se firman TODAS las versiones que generes aquí.
Una vez cargada, no hace falta tocarla de nuevo. Guárdala tú también en un
lugar seguro por si alguna vez quieres firmar algo fuera de GitHub Actions
con la misma clave.

> Nota: como las versiones generadas aquí llevan una firma distinta a la del
> FOX RANK original, quien ya tenga la app instalada deberá desinstalarla
> antes de instalar una versión nueva generada por este sistema (no se puede
> "actualizar" sobre una firma distinta). Es normal y esperado.

## Cómo probar un build a mano (sin el panel web)

1. Ve a la pestaña **Actions** de este repo.
2. Elige el workflow **"Web build Android (panel)"**.
3. Pulsa **Run workflow** y completa:
   - `app_name`: el nombre que quieras probar (ej. `MiApp`)
   - `accent_color`: un color hex (ej. `#3CD616`)
   - deja `icon_path` / `logo_path` / `assets_ref` vacíos por ahora (eso es
     para cuando el panel suba imágenes; de momento solo probamos nombre y
     color)
4. Dale **Run workflow** y espera a que termine (unos minutos).
5. Al terminar, abre esa ejecución y baja el archivo de la sección
   **Artifacts** (se llama `apk-<numero>`). Es un .zip con el `.apk` adentro.
6. Instálalo en un teléfono o emulador para ver el resultado.

## Cómo funciona por dentro

1. Descarga `apktool` (no viene instalado en el runner).
2. Descompila `template/FoxRank-template.apk` con apktool -> recursos
   legibles (`res/values/strings.xml`, `res/values/colors.xml`, imágenes).
3. `scripts/customize_apk.py` cambia:
   - `app_name` en `strings.xml`
   - `colorAccent`, `colorControlHighlight`, `colorControlNormal` en
     `colors.xml`
   - el ícono (`res/mipmap-xhdpi-v4/ic_launcher.png`) y el logo
     (`res/drawable-xhdpi-v4/eee.png`), si se mandó una imagen
4. Recompila con apktool.
5. Firma y alinea con `apksigner`/`zipalign` (vienen con el runner de
   Ubuntu de GitHub).
6. Sube el `.apk` firmado como artifact de la ejecución.

## Siguiente paso (cuando lo apruebes)

Conectar esto al panel web, igual que "Crear IPA": un botón "Crear APK" que
suba el logo, dispare este workflow con `workflow_dispatch` y ofrezca
descargar el resultado. Eso se hace editando el panel en Orbit — todavía no
se ha tocado nada ahí.
