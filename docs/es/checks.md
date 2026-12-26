# Qué se comprueba

[English](../checks.md) · [Italiano](../it/checks.md) · [Deutsch](../de/checks.md) · [Français](../fr/checks.md) · **Español** · [Português](../pt/checks.md) · [हिन्दी](../hi/checks.md) · [简体中文](../zh/checks.md) · [日本語](../ja/checks.md)

## En el PC: `screens`

Cada pantalla, en cada formato e idioma, se abre dos veces: sin ventana para el diseño, y con una ventana pequeña para las imágenes. El juego funciona dentro de un viewport tan grande como el teléfono, con los ajustes de estiramiento de tu proyecto, así que el tamaño de tu monitor no importa.

### Diseño

Se basa en la posición de los nodos, no en la imagen, así que no necesita referencia y funciona desde la primera vez. El resumen está en inglés:

| En el resumen | Significado |
|---|---|
| `text outside the screen`, `button outside the screen` | texto o botón fuera de la pantalla, aunque sea en parte; lo que está en un `ScrollContainer`, o en un nodo que recorta su contenido, no cuenta |
| `text leaves its box` | el texto sobresale del `Panel`, `PanelContainer`, `ColorRect` o `NinePatchRect` sobre el que está |
| `text is cut` | un `Label`, un `RichTextLabel` o un botón que acorta su texto para que quepa |
| `texts overlap`, `buttons overlap`, `text and button overlap` | textos y botones que se superponen; lo que tapa un recuadro opaco no cuenta |
| `characters missing from the font` | la fuente mostraría un cuadro vacío, o tomaría el carácter del sistema, que cambia de un teléfono a otro |
| `missing translation` | una clave que los otros idiomas tienen y este no |

Un defecto que de momento tiene que quedarse pasa a los conocidos con **Known defects**, o `accept defects`: desde entonces solo se avisa de los nuevos. Un defecto que está a propósito va en `ignore()`, en la [lista de pantallas](scenes.md).

### Imágenes

Cada imagen se compara con la de `tests/phonelab/reference/desktop`. Si ha cambiado, los resultados contienen un archivo cuyo nombre empieza por `CHANGED_`: antes a la izquierda, ahora a la derecha, con un marco rojo alrededor de la diferencia.

![Una imagen que ha cambiado: antes a la izquierda, ahora a la derecha](../images/changed.png)

Un cambio no es un fallo: está bien si lo querías. **All pictures**, o `accept pictures`, lo convierte en la nueva referencia. Con `--strict` cuenta como fallo, lo cual es útil en una compilación automática.

### Trabajo gráfico

Es el número de llamadas de dibujo y de formas enviadas a la tarjeta gráfica, y de nodos que se vuelven a dibujar en cada fotograma, para una pantalla quieta. A diferencia de los fotogramas por segundo, estos números no dependen del PC. Se avisa de un aumento de más de un cuarto. El tercer número ayuda a encontrar una etiqueta que se actualiza todo el tiempo sin cambiar.

## En el PC: `frames`

¿Es esta versión más lenta que una más antigua? Las dos reproducen las mismas animaciones por turnos en el mismo PC, sin ventana. El número es el tiempo que necesita el procesador para cada fotograma, y para cada fotograma cuenta el turno más rápido, para que los otros programas no molesten. Hay 3 turnos, y hasta 6 si algo parece más lento. Se avisa de dos cosas:

- `SLOWER FRAMES`: el fotograma normal tarda al menos un 20 % más, y al menos 0,3 ms más.
- `A NEW STUTTER`: el peor fotograma tarda al menos un 40 % más, y al menos 2 ms más.

No mide la tarjeta gráfica. El número de una sola versión no significa nada: solo cuenta la comparación.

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

## Juegos en 3D

Las imágenes, el trabajo gráfico, la fluidez y el teléfono simulado funcionan como en 2D. Las comprobaciones del diseño solo miran textos y botones: un objeto del mundo 3D fuera de su sitio solo se nota porque la imagen ha cambiado. `frames` no mide la tarjeta gráfica, que en 3D suele tener más trabajo: compara la fluidez también con `phone --against`, y prueba un teléfono real. Las imágenes en el PC se hacen con el renderizador que tu proyecto usa en los teléfonos.

## Qué no se comprueba

La velocidad real, el calor y la batería de un teléfono, el sonido, los anuncios y las compras reales, servicios como Play Games, las muescas y cámaras en la pantalla, y si el juego es bonito y divertido. Un teléfono simulado usa el procesador y la tarjeta gráfica del PC, así que sigue probando tu juego también en un teléfono real.
