# Qué se comprueba

[English](../checks.md) · [Italiano](../it/checks.md) · [Deutsch](../de/checks.md) · [Français](../fr/checks.md) · **Español** · [Português](../pt/checks.md) · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## En el PC: `screens`

Cada pantalla, en cada formato e idioma, se abre dos veces: sin ventana para el diseño, y con una ventana pequeña para las imágenes. El juego funciona dentro de un viewport tan grande como el teléfono, con los ajustes de estiramiento de tu proyecto, así que el tamaño de tu monitor no importa.

### Diseño

Se basa en la posición de los nodos, no en la imagen, así que no necesita referencia y funciona desde la primera vez. El resumen está en inglés:

| En el resumen | Significado |
|---|---|
| `text outside the screen`, `button outside the screen` | texto o botón fuera de la pantalla, aunque sea en parte; lo que está en un `ScrollContainer`, o en un nodo que recorta su contenido, no cuenta. Se incluyen los botones para los dedos, `TouchScreenButton` |
| `text leaves its box` | el texto sobresale del `Panel`, `PanelContainer`, `ColorRect` o `NinePatchRect` sobre el que está |
| `text is cut` | un `Label`, un `RichTextLabel` o un botón que acorta su texto para que quepa |
| `texts overlap`, `buttons overlap`, `text and button overlap` | textos y botones que se superponen; lo que tapa un recuadro opaco no cuenta |
| `characters missing from the font` | la fuente mostraría un cuadro vacío, o tomaría el carácter del sistema, que cambia de un teléfono a otro |
| `missing translation` | una clave que los otros idiomas tienen y este no |
| `text partly hidden by an object` | solo para los textos escritos dentro de un mundo 3D, con `Label3D` |
| `3D world without a camera` | hay objetos 3D, pero ninguna cámara que los muestre |
| `text under the camera`, `button under the camera` | solo en el teléfono simulado: una cámara en la pantalla tapa parte de un texto, o más de una décima parte de un botón |

Un defecto que de momento tiene que quedarse pasa a los conocidos con **Known defects**, o `accept defects`: desde entonces solo se avisa de los nuevos. Un defecto que está a propósito va en `ignore()`, en la [lista de pantallas](scenes.md).

### Imágenes

Cada imagen se compara con la de `tests/phonelab/reference/desktop`. Si ha cambiado, los resultados contienen un archivo cuyo nombre empieza por `CHANGED_`: antes a la izquierda, ahora a la derecha, con un marco rojo alrededor de la diferencia.

![Una imagen que ha cambiado: antes a la izquierda, ahora a la derecha](../images/changed.png)

Un cambio no es un fallo: está bien si lo querías. **All pictures**, o `accept pictures`, lo convierte en la nueva referencia. Con `--strict` cuenta como fallo, lo cual es útil en una compilación automática.

### Objetos del mundo 3D

El sitio de cada objeto 3D en la pantalla se compara con el que tenía, en el primer formato y el primer idioma. El resumen dice `3D object gone` (desaparecido), `new 3D object` (nuevo) o `3D object moved` (movido) cuando se ha movido más de un 1 % de la pantalla, con el nombre del objeto. Si se ha movido casi todo, lo dice en una sola línea: probablemente la cámara está en otro sitio.

También son cambios, y no errores: **All pictures** los acepta junto con las imágenes. Las partículas quedan fuera, porque nunca están dos veces en el mismo sitio.

### Trabajo gráfico

Es el número de llamadas de dibujo y de formas enviadas a la tarjeta gráfica, sombras incluidas, y de nodos que se vuelven a dibujar en cada fotograma, para una pantalla quieta. A diferencia de los fotogramas por segundo, estos números no dependen del PC. Se avisa de un aumento de más de un cuarto. El tercer número ayuda a encontrar una etiqueta que se actualiza todo el tiempo sin cambiar.

## En el PC: `frames`

¿Es esta versión más lenta que una más antigua? Las dos reproducen las mismas animaciones por turnos en el mismo PC. Phone Lab mide el tiempo que cada fotograma le cuesta al procesador, sin ventana, y después a la tarjeta gráfica, con una ventana pequeña. Para cada fotograma cuenta el turno más rápido, para que los otros programas no molesten. Hay 3 turnos, y hasta 6 si algo parece más lento. Se avisa de dos cosas:

- `SLOWER FRAMES`: el fotograma normal tarda al menos un 20 % más, y al menos 0,3 ms más de procesador o 0,1 ms más de tarjeta gráfica.
- `A NEW STUTTER`: el peor fotograma tarda al menos un 40 % más, y al menos 2 ms más de procesador o 1 ms más de tarjeta gráfica.

La tarjeta gráfica de un PC es mucho más rápida que la de un teléfono, así que una diferencia pequeña aquí puede ser grande allí. El número de una sola versión no significa nada: solo cuenta la comparación.

La versión más antigua es una etiqueta, una rama o un commit de git, o una carpeta (su ruta empieza en la carpeta del juego). Recibe el `addons/phonelab` y la lista de pantallas de hoy, así que una animación que use algo que la versión más antigua no tenía no se puede comparar.

## En el teléfono simulado: `phone`

| Prueba | Qué hace |
|---|---|
| `launch` | sin datos guardados, el juego se abre y muestra algo |
| `screens` | cada pantalla en cada formato: las mismas comprobaciones del diseño, hechas por el juego en el teléfono, e imágenes comparadas con `reference/phone` |
| `resume` | botón de inicio y vuelta: el juego está en primer plano, responde y no está en negro |
| `idle` | cuántas veces por segundo se dibuja la primera pantalla mientras nadie la toca, con un límite si pones `max_idle_fps` |
| las tuyas | ver [Pruebas en el teléfono simulado](phone-tests.md) |
| `smoothness` | solo con `--against`: los intervalos entre fotogramas, contados por Android, comparados con la versión más antigua |

Después de cada prueba se buscan en el registro del teléfono errores de los scripts, cierres inesperados y bloqueos.

<a id="cameras"></a>

### Cámaras en la pantalla

Muchos teléfonos tienen una cámara dentro de la pantalla, o una muesca. Al final de `screens`, en el primer formato, Android finge tener una arriba a la izquierda, luego una muesca en el centro, luego una cámara arriba a la derecha, y cada pantalla se vuelve a abrir con cada una de ellas. Las imágenes tienen un nombre que empieza por `camera_`, y no se comparan con ninguna referencia. La forma negra que se ve es la zona que Android pide a los juegos que dejen libre, un poco más grande que la cámara.

Izquierda y derecha son las de un teléfono en vertical. En horizontal, la misma cámara queda cerca de un pulgar, y cerca del otro cuando el teléfono se gira hacia el otro lado. Por eso un juego en horizontal que puede girar, con `Sensor Landscape` como orientación en los ajustes del proyecto, se prueba en los dos sentidos. El resumen dice entonces `turned the other way`, y el nombre de la imagen contiene `turned`.

Para dejarle sitio, un juego pregunta dónde está la cámara con `DisplayServer.get_display_cutouts()`, o qué parte de la pantalla está libre con `DisplayServer.get_display_safe_area()`. Lo que está dentro de un `ScrollContainer` no cuenta. Con `cameras`, en los [ajustes](configuration.md), eliges cuáles probar.

<a id="3d"></a>

## Juegos en 3D

Lo que se comprueba en 2D se comprueba también en 3D: textos y botones, imágenes, trabajo gráfico, fluidez, y el teléfono simulado con toques reales, también en objetos 3D. Además, Phone Lab mira dentro del mundo: sus objetos, sus textos y su cámara. Las imágenes en el PC se hacen con el renderizador que tu proyecto usa en los teléfonos.

Se ha probado con una escena pequeña y con un juego completo, Truck Town, uno de los ejemplos oficiales de Godot. En copias de ese juego rotas de 16 maneras distintas notó las 16, y en el juego sano no dio falsas alarmas. Lo que conviene saber:

- No sabe dónde debería estar un objeto: te dice qué ha cambiado respecto a la referencia. Mira con atención las primeras imágenes.
- Un `GridMap` no se comprueba como objeto, y un `MultiMeshInstance3D` cuenta como un solo objeto: lo que cambia dentro de ellos solo se nota en la imagen.
- Solo un `MeshInstance3D` que no sea transparente ni tenga esqueleto puede ocultar un texto.
- En un juego donde la cámara se mueve, un texto del mundo cortado por el borde de la pantalla puede ser normal. Acéptalo una vez con **Known defects**, o ponlo en `ignore()`.
- A un teléfono le cuesta mucho más el 3D que a un PC: compara también con `phone --against`, y prueba un teléfono real.

## Qué no se comprueba

La velocidad real, el calor y la batería de un teléfono, el sonido, los anuncios y las compras reales, servicios como Play Games, las cámaras y muescas de otras formas y tamaños, y si el juego es bonito y divertido. Un teléfono simulado usa el procesador y la tarjeta gráfica del PC, así que sigue probando tu juego también en un teléfono real.
