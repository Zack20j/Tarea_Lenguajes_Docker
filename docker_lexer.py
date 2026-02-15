import re
import sys

# ============================================================
# TABLA DE TOKENS
# ------------------------------------------------------------
# Esta lista define las categorías léxicas que el analizador
# reconocerá dentro del texto de entrada (normalmente un Dockerfile).
# El orden sí importa. Se evalúa de arriba hacia abajo y la primera
# coincidencia válida para cada fragmento de texto es la que gana.

TOKEN_SPECIFICATION = [
    # Captura desde # hasta el final de la línea.
    ('COMENTARIO',  r'#.*'),

    # Palabras reservadas típicas de Dockerfile.
    # \b asegura límites de palabra (evita coincidencias parciales).
    ('INSTRUCCION', r'\b(FROM|RUN|CMD|LABEL|EXPOSE|ENV|ADD|COPY|ENTRYPOINT|VOLUME|USER|WORKDIR|ARG|ONBUILD|STOPSIGNAL|HEALTHCHECK|SHELL)\b'),

    # Cadenas entre comillas dobles o simples.
    ('STRING',      r'"[^"]*"|\'[^\']*\''),

    # Variables de entorno estilo shell: $NOMBRE_VARIABLE.
    ('VARIABLE',    r'\$[a-zA-Z_][a-zA-Z0-9_]*'),

    # Token genérico para rutas, etiquetas de imagen, argumentos, etc.
    # Ejemplos: python:3.11-slim, /app, requirements.txt
    ('VALOR',       r'[a-zA-Z0-9\.\/\_\-\:]+'),

    # Se usa para actualizar el contador de líneas.
    ('NUEVA_LINEA', r'\n'),

    # Se reconoce para ignorarlo sin producir token.
    ('ESPACIO',     r'[ \t]+'),

    # Captura cualquier carácter no reconocido por reglas anteriores.
    ('ERROR',       r'.'),
]

def lexer(codigo_fuente):
    # ============================================================
    # FUNCIÓN PRINCIPAL DEL ANALIZADOR LÉXICO
    # ------------------------------------------------------------

    # Construimos una regex maestra uniendo todas las reglas.
    # Formato de cada parte: (?P<NOMBRE>patron)
    # Esto permite saber qué token coincidió con match.lastgroup.
    regex_maestra = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPECIFICATION)

    # Contador de línea para reportes y trazabilidad.
    linea_actual = 1

    # Lista acumuladora de tokens válidos (no espacios ni saltos de línea).
    tokens_encontrados = []

    # Recorremos todas las coincidencias en orden de aparición.
    # IGNORECASE permite reconocer instrucciones en mayúscula/minúscula.
    for match in re.finditer(regex_maestra, codigo_fuente, re.IGNORECASE):
        # Tipo de token detectado (nombre del grupo que coincidió).
        tipo = match.lastgroup

        # Texto literal que coincidió con el patrón.
        valor = match.group()
        
        # Si es salto de línea, solo incrementamos contador.
        if tipo == 'NUEVA_LINEA':
            linea_actual += 1

        # Si es espacio/tab, se ignora completamente.
        elif tipo == 'ESPACIO':
            continue

        # Si cae en ERROR, reportamos carácter ilegal.
        # No se agrega a la lista de tokens válidos.
        elif tipo == 'ERROR':
            print(f"--> Error Léxico en línea {linea_actual}: Carácter ilegal '{valor}'")

        # Caso normal: guardamos token reconocido.
        else:
            tokens_encontrados.append({
                "Línea": linea_actual,
                "Tipo": tipo,
                "Valor": valor
            })
            
    # Retornamos todos los tokens recolectados.
    return tokens_encontrados

def cargar_codigo_fuente():

    # Si se pasa una ruta como argumento: python docker_lexer.py miDockerfile
    # se usa esa ruta.
    # Si no se pasa argumento, usa por defecto "Dockerfile".

    # sys.argv[0] es el nombre del script.
    # sys.argv[1] sería la ruta opcional al archivo a analizar.
    ruta = sys.argv[1] if len(sys.argv) > 1 else 'Dockerfile'

    # Abrimos y leemos todo el contenido del archivo en UTF-8.
    with open(ruta, 'r', encoding='utf-8') as archivo:
        # Devolvemos contenido + ruta para mostrar contexto al usuario.
        return archivo.read(), ruta


if __name__ == "__main__":
    try:
        # Cargamos el código fuente a analizar desde archivo.
        codigo_fuente, ruta_analizada = cargar_codigo_fuente()

        # Encabezado informativo de la salida.
        print(f"Analizando archivo: {ruta_analizada}")
        print(f"{'LÍNEA':<7} | {'TIPO':<15} | {'VALOR'}")
        print("-" * 40)

        # Recorremos e imprimimos cada token reconocido.
        for t in lexer(codigo_fuente):
            print(f"{t['Línea']:<7} | {t['Tipo']:<15} | {t['Valor']}")

    # Si el archivo no existe, se muestra mensaje amigable.
    except FileNotFoundError:
        print("No se encontró el archivo Dockerfile. También puedes pasar una ruta como argumento.")