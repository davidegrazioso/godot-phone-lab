# Cuando algo no funciona

[English](../troubleshooting.md) · [Italiano](../it/troubleshooting.md) · [Deutsch](../de/troubleshooting.md) · [Français](../fr/troubleshooting.md) · **Español** · [Português](../pt/troubleshooting.md) · [हिन्दी](../hi/troubleshooting.md) · [简体中文](../zh/troubleshooting.md) · [日本語](../ja/troubleshooting.md)

**Check this computer**, o `python addons/phonelab/phonelab.py doctor`, dice qué falta. Los registros están en `.phonelab`.

**El panel dice que Phone Lab no ha arrancado («Phone Lab did not start»).** Falta Python o Pillow, o Godot no encuentra Python. Escribe la ruta completa del programa Python en Editor > Configuración del editor > Phone Lab > Python.

**El panel prueba el juego tal como estaba antes del último cambio.** Las pruebas leen los archivos del disco: guarda antes las escenas y los scripts.

**No se encuentra Godot.** Esto solo pasa desde un terminal: el panel usa el Godot en el que está. Define la variable `GODOT`, o escribe `godot = "C:/path/to/Godot.exe"` en `phonelab.local.toml`. En Windows se usa automáticamente el `_console.exe` que está a su lado, porque el otro no escribe sus mensajes.

**La copia de prueba no se ha construido.** Lee `.phonelab/phone/build.txt`. Normalmente faltan las plantillas de exportación (Editor > Administrar plantillas de exportación), o la ruta de Java o del SDK de Android no está en Editor > Configuración del editor > Exportar > Android. Asegúrate primero de que puedes exportar el juego desde Godot.

**El teléfono simulado no arranca.** Lee `.phonelab/phone/emulator.txt`. La virtualización debe estar activada en la BIOS (a menudo «SVM Mode» o «Intel VT-x»). Si el mismo teléfono simulado está abierto en Android Studio, ciérralo. También necesita algunos GB libres en el disco.

**Las imágenes del teléfono están en negro.** El emulador no consigue volver a leer los shaders que el juego guardó la primera vez. Phone Lab los borra antes de abrir el juego. Si sigue pasando, prueba `gpu = "swiftshader_indirect"`.

**Las pruebas del teléfono dan errores que no existen.** El teléfono simulado necesita un ordenador libre. Con otros programas pesados abiertos baja a pocos fotogramas por segundo y pierde toques. No ejecutes `screens` y `phone` al mismo tiempo.

**Las imágenes cambian en otro ordenador.** Tarjetas gráficas distintas dibujan los bordes de forma un poco diferente. Haz las imágenes de referencia en el ordenador que ejecuta las pruebas, o sube `color_tolerance` y `changed_part`. Las referencias del teléfono dependen también de la versión de Android.

**Una imagen cambia en cada prueba.** Algo en esa pantalla es aleatorio, o usa el reloj. Mira los consejos en [La lista de pantallas](scenes.md).

**Lo que dibuja un autoload no está en las imágenes.** En el PC, el juego funciona en su propio viewport, y los autoloads quedan fuera. Las pruebas del teléfono sí los ven.

**`missing translation` no encuentra nada.** Funciona con archivos `.po` y con recursos `Translation` que conservan su lista de claves. Las traducciones importadas de `.csv` están comprimidas por defecto y no la conservan: desactiva la compresión en la pestaña Importación.
