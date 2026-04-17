"""
Módulo de formateo de mensajes para WhatsApp.
Aplica automáticamente los estilos de texto soportados por WhatsApp:
- Negrita: *texto*
- Cursiva: _texto_
- Tachado: ~texto~
- Monoespaciado: ```texto```

No utiliza tablas, convirtiendo cualquier tabla encontrada a formato de texto.
"""

import re
from typing import Optional


class WhatsAppFormatter:
    """Formateador de mensajes para WhatsApp con estilos avanzados."""
    
    @staticmethod
    def format_message(message: str) -> str:
        """
        Aplica formateo completo al mensaje para WhatsApp.
        
        Args:
            message: Texto a formatear
            
        Returns:
            Texto formateado con estilos de WhatsApp
        """
        if not message:
            return message
            
        # Aplicar formatos en orden específico
        formatted = message
        
        # 1. Proteger bloques de código (```...```)
        code_blocks = []
        formatted = WhatsAppFormatter._extract_code_blocks(formatted, code_blocks)
        
        # 2. Convertir tablas a formato de texto
        formatted = WhatsAppFormatter._convert_tables_to_text(formatted)
        
        # 3. Formatear títulos (líneas que empiezan con # o están en **línea**)
        formatted = WhatsAppFormatter._format_headers(formatted)
        
        # 4. Formatear palabras clave entre [[ ]]
        formatted = WhatsAppFormatter._format_keywords(formatted)
        
        # 5. Formatear código inline
        formatted = WhatsAppFormatter._format_inline_code(formatted)
        
        # 6. Restaurar bloques de código
        formatted = WhatsAppFormatter._restore_code_blocks(formatted, code_blocks)
        
        # 7. Limpiar saltos de línea excesivos
        formatted = WhatsAppFormatter._clean_line_breaks(formatted)
        
        return formatted
    
    @staticmethod
    def _extract_code_blocks(text: str, code_blocks: list) -> str:
        """Extrae bloques de código y los reemplaza con placeholders."""
        def replace_code_block(match):
            code_blocks.append(match.group(0))
            return f"<<<CODE_BLOCK_{len(code_blocks) - 1}>>>"
        
        # Buscar ```...``` (multilinea o inline)
        pattern = r'```[\s\S]*?```'
        return re.sub(pattern, replace_code_block, text)
    
    @staticmethod
    def _restore_code_blocks(text: str, code_blocks: list) -> str:
        """Restaura los bloques de código originales."""
        for i, block in enumerate(code_blocks):
            text = text.replace(f"<<<CODE_BLOCK_{i}>>>", block)
        return text
    
    @staticmethod
    def _convert_tables_to_text(text: str) -> str:
        """
        Convierte tablas Markdown a formato de texto plano.
        Tablas detectadas: con | separadores
        """
        lines = text.split('\n')
        result = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            
            # Detectar línea de tabla (contiene | y no es una línea de código)
            if '|' in line and not line.strip().startswith('`'):
                # Esta es una tabla, agrupar todas las líneas de la tabla
                table_lines = [line]
                i += 1
                
                # Recopilar líneas siguientes que sean parte de la tabla
                while i < len(lines) and '|' in lines[i] and not lines[i].strip().startswith('`'):
                    table_lines.append(lines[i])
                    i += 1
                
                # Convertir tabla a formato de texto
                formatted_table = WhatsAppFormatter._parse_table_to_text(table_lines)
                result.append(formatted_table)
                continue
            
            result.append(line)
            i += 1
        
        return '\n'.join(result)
    
    @staticmethod
    def _strip_wrapping_formatting(text: str) -> str:
        """Elimina envoltorios de negrita/cursiva/tachado simples del texto."""
        stripped = text.strip()
        for wrapper in [r'\*\*', r'\*', r'__', r'_', r'~']:
            pattern = re.compile(rf'^{wrapper}(.*?){wrapper}$')
            match = pattern.match(stripped)
            if match:
                stripped = match.group(1).strip()
                break
        return stripped

    @staticmethod
    def _parse_table_to_text(table_lines: list) -> str:
        """Convierte líneas de tabla a formato de texto legible."""
        if not table_lines:
            return ""
        
        # Extraer encabezados (primera línea)
        header_line = table_lines[0]
        headers = [WhatsAppFormatter._strip_wrapping_formatting(h) for h in header_line.split('|') if h.strip()]
        
        # Saltar línea separadora (segunda línea, usualmente)
        start_data = 1
        if len(table_lines) > 1 and all(c in '-| ' for c in table_lines[1]):
            start_data = 2
        
        # Procesar filas de datos
        rows = []
        for line in table_lines[start_data:]:
            cells = [c.strip() for c in line.split('|') if c.strip()]
            if cells:
                rows.append(cells)
        
        # Construir formato de texto
        result = []
        
        # Encabezado
        if headers:
            result.append("*" + " | ".join(headers) + "*")  # Título en negrita
            result.append("-" * 40)  # Separador visual
        
        # Filas
        for row in rows:
            formatted_row = []
            for header, cell in zip(headers, row):
                formatted_row.append(f"*{header}:* {cell}")
            result.append("\n".join(formatted_row))
            result.append("")  # Línea vacía entre filas
        
        return "\n".join(result)
    
    @staticmethod
    def _format_headers(text: str) -> str:
        """
        Formatea títulos/encabezados con negrita.
        Detecta: líneas que empiezan con # y limpia marcadores Markdown redundantes.
        """
        lines = text.split('\n')
        result = []
        
        for line in lines:
            header_match = re.match(r'^(?P<hashes>#+)\s+(?P<content>.*)$', line)
            if header_match:
                content = header_match.group('content').strip()

                # Si el contenido comienza con un bloque en negrita, conservamos ese texto como el título principal.
                bold_prefix_match = re.match(r'^\*\*(.+?)\*\*(.*)$', content)
                if bold_prefix_match:
                    heading_text = bold_prefix_match.group(1).strip()
                    rest_text = bold_prefix_match.group(2).strip()
                    if rest_text:
                        result.append(f"*{heading_text}* {rest_text}".strip())
                    else:
                        result.append(f"*{heading_text}*")
                    continue

                stripped_content = WhatsAppFormatter._strip_wrapping_formatting(content)
                result.append(f"*{stripped_content}*")
            elif re.match(r'^[=\-]{3,}', line):
                result.append(line)
            else:
                result.append(line)
        
        return '\n'.join(result)
    
    @staticmethod
    def _format_keywords(text: str) -> str:
        """
        Formatea palabras clave envueltas en [[ ]] a negrita.
        Ejemplo: [[TODO]] -> *TODO*
        """
        return re.sub(r'\[\[(.+?)\]\]', r'*\1*', text)
    
    @staticmethod
    def _format_inline_code(text: str) -> str:
        """
        Formatea código inline (entre backticks) a monoespaciado.
        `variable` -> ```variable```
        """
        # Cambiar `texto` a ```texto```
        return re.sub(r'`([^`]+)`', r'```\1```', text)
    
    @staticmethod
    def _clean_line_breaks(text: str) -> str:
        """Reduce saltos de línea excesivos (más de 2 consecutivos)."""
        # Reemplazar 3 o más saltos de línea con solo 2
        return re.sub(r'\n\n\n+', '\n\n', text)
    
    @staticmethod
    def add_emphasis(text: str, style: str = 'bold') -> str:
        """
        Agrega énfasis a un texto usando el estilo especificado.
        
        Estilos disponibles:
        - 'bold': *texto* (negrita)
        - 'italic': _texto_ (cursiva)
        - 'strikethrough': ~texto~ (tachado)
        - 'monospace': ```texto``` (monoespaciado)
        
        Args:
            text: Texto a enfatizar
            style: Estilo a aplicar
            
        Returns:
            Texto con énfasis aplicado
        """
        if style == 'bold':
            return f"*{text}*"
        elif style == 'italic':
            return f"_{text}_"
        elif style == 'strikethrough':
            return f"~{text}~"
        elif style == 'monospace':
            return f"```{text}```"
        else:
            return text
    
    @staticmethod
    def format_list(items: list, ordered: bool = False, indent: int = 0) -> str:
        """
        Formatea una lista de items para WhatsApp.
        
        Args:
            items: Lista de strings a formatear
            ordered: Si True, usa lista numerada; si False, usa viñetas
            indent: Número de espacios para indentar
            
        Returns:
            String con la lista formateada
        """
        prefix = " " * indent
        formatted_items = []
        
        for i, item in enumerate(items, 1):
            if ordered:
                formatted_items.append(f"{prefix}{i}. {item}")
            else:
                formatted_items.append(f"{prefix}• {item}")
        
        return "\n".join(formatted_items)
    
    @staticmethod
    def format_structured_message(
        title: str = "",
        sections: dict = None,
        footer: str = ""
    ) -> str:
        """
        Construye un mensaje estructurado con secciones bien formateadas.
        
        Args:
            title: Título del mensaje (en negrita)
            sections: Diccionario con {nombre_sección: contenido}
            footer: Pie de página
            
        Returns:
            Mensaje completo formateado
        """
        parts = []
        
        if title:
            parts.append(f"*{title}*")
            parts.append("-" * 40)
        
        if sections:
            for section_name, content in sections.items():
                parts.append(f"\n*{section_name}*")
                parts.append(str(content))
        
        if footer:
            parts.append(f"\n_{footer}_")
        
        result = "\n".join(parts)
        return WhatsAppFormatter.format_message(result)


# Función wrapper para uso rápido
def format_for_whatsapp(message: str) -> str:
    """
    Función simplificada para formatear mensajes para WhatsApp.
    
    Args:
        message: Texto a formatear
        
    Returns:
        Texto formateado
    """
    return WhatsAppFormatter.format_message(message)
