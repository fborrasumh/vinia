# VinIA

Atlas y cata a ciegas de los vinos del mundo para la asignatura 3194, *Vinos del Mundo* (Máster Universitario en Viticultura y Enología, Universidad Miguel Hernández de Elche). Aplicación web de un solo fichero, en español, inglés y portugués.

**Usar la app:** https://fborrasumh.github.io/vinia/

**Estado:** versión 1.0.0. El contenido es un borrador pendiente de revisión por el profesorado.

## Para el alumnado

- **Atlas:** 38 zonas (22 del Viejo Mundo y 16 del Nuevo) con clima, suelos, uvas, subzonas, estilos y escalera de calidad. Un modo para localizarlas en el mapa.
- **Cata a ciegas:** 32 vinos típicos descritos por fases. Se deduce la uva, el clima, el origen y la pista que lo sostiene. El código corrige y explica por qué no encaja la uva elegida.
- **Ficha de cata:** con la estructura de la guía (cata 60 %, bodega 20 %, zona 20 %). La app avisa de lo que falta o no cuadra; no puntúa.
- **Test y simulacro:** 111 preguntas, 36 redactadas y 75 generadas a partir del Atlas, con repaso espaciado. El simulacro tiene 30 preguntas y cuatro fallos restan un acierto.
- **Subzonas y pechakucha:** los ocho apartados que pide la guía, aviso si la zona es genérica y ensayo con reloj de 20 × 20 segundos.
- **Progreso y entrega:** dominio estimado, calculadora con los pesos y mínimos de la guía y descarga de la entrega cifrada.

## Para el profesorado

1. Abre **Panel del profesorado**, crea una clase y elige una contraseña (mínimo 12 caracteres).
2. Comparte el enlace de la clase y descarga la **copia de la clase**.
3. Recoge los JSON y cárgalos todos a la vez.
4. Revisa la nota propuesta, puntúa las fichas y los trabajos con los criterios de la guía y confirma. Exporta las notas (CSV) y los informes (Word).

La nota propuesta se calcula volviendo a corregir todas las respuestas. Los pesos se pueden cambiar. La guía no asigna puntos a esta app: decide el profesorado si cuenta.

**Si se pierde la contraseña, no se puede recuperar nada.** Las entregas se cifran en el navegador del estudiante (ECDH P-256 y AES-GCM) y solo se abren con la clave privada de la clase, protegida con la contraseña (PBKDF2-SHA-256, 600 000 iteraciones).

## Límites

- La guía docente solo da dos unidades, sin lista de zonas. La selección, los perfiles de uvas y vinos y las preguntas son una propuesta.
- La cata simulada entrena la deducción, no los sentidos. Una botella real puede apartarse del perfil.
- Las cifras por país son preliminares de 2025 (OIV, mayo de 2026).
- Quien conozca el código puede fabricar actividad falsa antes de cifrarla. Los avisos del panel son señales, no pruebas.
- No se ha medido si la app mejora el aprendizaje.

## Cómo se usa la IA

Es opcional y con la clave de cada persona (OpenAI, Google Gemini o Anthropic Claude). Solo hace preguntas sobre lo que el estudiante ha escrito en sus fichas y trabajos. No corrige, no pone notas y no redacta. El código comprueba que la frase que cita la IA está en el texto; si no, la descarta.

## Privacidad

La actividad y la clave de IA se guardan solo en el navegador. Antes del primer envío a la IA se muestra lo que sale, con correos, teléfonos, DNI y el nombre enmascarados.

## Adaptarla

Cambia `src/curriculum.js` (guía, zonas, uvas y vinos) y `src/preguntas.js`, y ejecuta `python3 build.py`. Pruebas: `node tests/nucleo_test.js` (avisa, por ejemplo, si un origen «falso» también sería defendible) y `python3 tests/smoke_test.py`.

## Autoría

Fernando Borrás Rocher, David Bernardo López Lluch e Irene Arias Navarro (Universidad Miguel Hernández de Elche), y María Ascensión Molina Huertas (profesora externa del Máster Universitario en Viticultura y Enología, UMH). Construida a partir de la Guía Docente 2026-2027 de la asignatura 3194.

ORCID: Fernando Borrás Rocher [0000-0002-5519-4573](https://orcid.org/0000-0002-5519-4573) · David Bernardo López Lluch [0000-0001-7901-7208](https://orcid.org/0000-0001-7901-7208) · Irene Arias Navarro [0000-0002-0537-9713](https://orcid.org/0000-0002-0537-9713). Pendiente el de María Ascensión Molina Huertas.

## Fuentes

- OIV. [State of the World Wine Sector in 2025](https://www.oiv.int/sites/default/files/2026-05/OIV-State_of_the_World_Wine_Sector_in_2025.pdf). 2026.
- Contornos del mapa: Natural Earth (dominio público), a través de world-atlas.

## Cómo citar

Borrás Rocher, F., López Lluch, D. B., Arias Navarro, I. y Molina Huertas, M. A. (2026). *VinIA* (v1.0.0) [Software]. (DOI en trámite)

## Licencia

MIT. Véase [LICENSE](LICENSE).
