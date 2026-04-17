"""
Pruebas para el formateador de WhatsApp.
Usar: python test_whatsapp_formatter.py
"""

import sys
sys.path.append('/home/dalex/Downloads/Agente_Asistente_Gestor_Documental/Agente')

from services.whatsapp_formatter import WhatsAppFormatter, format_for_whatsapp


def test_format_headers():
    """Prueba el formateo de títulos."""
    print("\n✅ TEST: Formateo de Títulos")
    print("-" * 50)
    
    test_cases = [
        ("# Título Principal", "*Título Principal*"),
        ("## Título Secundario", "*Título Secundario*"),
        ("### Título Terciario", "*Título Terciario*"),
    ]
    
    for input_text, expected in test_cases:
        result = WhatsAppFormatter.format_message(input_text)
        status = "✓" if expected in result else "✗"
        print(f"{status} Entrada: {input_text}")
        print(f"  Salida: {result}")


def test_table_conversion():
    """Prueba la conversión de tablas a texto."""
    print("\n✅ TEST: Conversión de Tablas")
    print("-" * 50)
    
    table_markdown = """| Estado | Tarea | Prioridad |
|--------|-------|-----------|
| ✅ | Análisis | Alta |
| 🔄 | Desarrollo | Media |
| ⏳ | Testing | Alta |"""
    
    result = WhatsAppFormatter.format_message(table_markdown)
    print("Entrada (Markdown):")
    print(table_markdown)
    print("\nSalida (Texto formateado):")
    print(result)
    
    # Validaciones
    has_no_pipes = result.count('|') < table_markdown.count('|')
    print(f"\n{'✓' if has_no_pipes else '✗'} Tabla convertida a texto")


def test_inline_code():
    """Prueba el formateo de código inline."""
    print("\n✅ TEST: Código Inline")
    print("-" * 50)
    
    test_cases = [
        ("Usa `variable` en tu código", "Usa ```variable``` en tu código"),
        ("El método `execute()` es crítico", "El método ```execute()``` es crítico"),
    ]
    
    for input_text, expected in test_cases:
        result = WhatsAppFormatter.format_message(input_text)
        status = "✓" if expected in result else "✗"
        print(f"{status} Entrada: {input_text}")
        print(f"  Salida: {result}")


def test_code_block_protection():
    """Prueba la protección de bloques de código."""
    print("\n✅ TEST: Protección de Bloques de Código")
    print("-" * 50)
    
    code_block = """Este es código:
```python
def hola():
    print("mundo")
```
Final del código."""
    
    result = WhatsAppFormatter.format_message(code_block)
    block_preserved = "```python" in result and "def hola():" in result
    print(f"{'✓' if block_preserved else '✗'} Bloque de código protegido")
    print(f"Salida:\n{result}")


def test_keywords_formatting():
    """Prueba el formateo de palabras clave entre [[ ]]."""
    print("\n✅ TEST: Palabras Clave")
    print("-" * 50)
    
    test_text = "Estado: [[CRÍTICO]] - Requiere [[ACCIÓN INMEDIATA]]"
    result = WhatsAppFormatter.format_message(test_text)
    
    has_critical = "*CRÍTICO*" in result
    has_action = "*ACCIÓN INMEDIATA*" in result
    
    print(f"Entrada: {test_text}")
    print(f"Salida: {result}")
    print(f"{'✓' if has_critical else '✗'} Palabras clave en negrita")


def test_emphasis_styles():
    """Prueba los diferentes estilos de énfasis."""
    print("\n✅ TEST: Estilos de Énfasis")
    print("-" * 50)
    
    text = "importante"
    
    bold = WhatsAppFormatter.add_emphasis(text, 'bold')
    italic = WhatsAppFormatter.add_emphasis(text, 'italic')
    strikethrough = WhatsAppFormatter.add_emphasis(text, 'strikethrough')
    monospace = WhatsAppFormatter.add_emphasis(text, 'monospace')
    
    print(f"Original: {text}")
    print(f"Negrita: {bold}")
    print(f"Cursiva: {italic}")
    print(f"Tachado: {strikethrough}")
    print(f"Monoespaciado: {monospace}")
    
    assert bold == "*importante*", "Negrita incorrecta"
    assert italic == "_importante_", "Cursiva incorrecta"
    assert strikethrough == "~importante~", "Tachado incorrecto"
    assert monospace == "```importante```", "Monoespaciado incorrecto"
    print("✓ Todos los estilos correctos")


def test_list_formatting():
    """Prueba el formateo de listas."""
    print("\n✅ TEST: Formateo de Listas")
    print("-" * 50)
    
    items = ["Tarea 1", "Tarea 2", "Tarea 3"]
    
    # Lista sin ordenar
    unordered = WhatsAppFormatter.format_list(items, ordered=False)
    print("Lista sin ordenar:")
    print(unordered)
    
    # Lista ordenada
    ordered = WhatsAppFormatter.format_list(items, ordered=True)
    print("\nLista ordenada:")
    print(ordered)
    
    assert "•" in unordered, "Viñeta no encontrada"
    assert "1." in ordered, "Número no encontrado"
    print("✓ Listas formateadas correctamente")


def test_structured_message():
    """Prueba la construcción de mensajes estructurados."""
    print("\n✅ TEST: Mensajes Estructurados")
    print("-" * 50)
    
    mensaje = WhatsAppFormatter.format_structured_message(
        title="📊 Reporte de Proyecto",
        sections={
            "Estado": "✅ En progreso",
            "Riesgos": "⚠️ 2 tareas en riesgo",
            "Acciones": "🎯 Reunión de seguimiento"
        },
        footer="Generado automáticamente"
    )
    
    print(mensaje)
    print("\n✓ Mensaje estructurado creado")


def test_combined_formatting():
    """Prueba combinación de múltiples formatos."""
    print("\n✅ TEST: Formateo Combinado")
    print("-" * 50)
    
    complex_message = """# 📋 Auditoría Completa

## Estado: [[CRÍTICO]]

| Fase | Estado | Riesgo |
|------|--------|--------|
| Análisis | ✅ | Bajo |
| Desarrollo | 🔄 | Alto |

### Recomendaciones
Usar `git commit -m` para actualizar cambios.

Próximos pasos:
- Revisar _documentación_
- Ejecutar *pruebas unitarias*
- ~Ignorar~ Atender warnings

_Reporte generado automáticamente_"""
    
    result = WhatsAppFormatter.format_message(complex_message)
    
    print("Entrada (con múltiples elementos):")
    print(complex_message)
    print("\n" + "=" * 50)
    print("Salida (formateada para WhatsApp):")
    print(result)


def test_clean_line_breaks():
    """Prueba la limpieza de saltos de línea excesivos."""
    print("\n✅ TEST: Limpieza de Saltos de Línea")
    print("-" * 50)
    
    messy = """Línea 1


Línea 2



Línea 3"""
    
    clean = WhatsAppFormatter.format_message(messy)
    excess_breaks = clean.count('\n\n\n')
    
    print(f"Saltos de línea excesivos antes: {messy.count(chr(10))}")
    print(f"Saltos de línea excesivos después: {clean.count(chr(10))}")
    print(f"{'✓' if excess_breaks == 0 else '✗'} Saltos de línea limpios")


def test_no_tables():
    """Verifica que no haya tablas en la salida."""
    print("\n✅ TEST: Verificación: Sin Tablas")
    print("-" * 50)
    
    test_messages = [
        "| Col1 | Col2 |\n|------|------|\n| A | B |",
        "# Título\n| X | Y |\n| 1 | 2 |",
        "Texto normal sin tablas"
    ]
    
    for msg in test_messages:
        formatted = WhatsAppFormatter.format_message(msg)
        pipe_count = formatted.count('|')
        
        # En la salida formateada, los | de tabla deben ser mínimos o convertidos
        # Solo contamos | que NO sean parte de separadores
        is_clean = not any(
            line.count('|') >= 2
            for line in formatted.split('\n')
            if '---' not in line  # Excluir líneas de separador
        )
        
        print(f"{'✓' if is_clean else '✗'} Mensaje: {msg[:30]}...")
        print(f"  Pipes en salida: {pipe_count}")


if __name__ == "__main__":
    print("=" * 50)
    print("🧪 SUITE DE PRUEBAS - WHATSAPP FORMATTER")
    print("=" * 50)
    
    try:
        test_format_headers()
        test_table_conversion()
        test_inline_code()
        test_code_block_protection()
        test_keywords_formatting()
        test_emphasis_styles()
        test_list_formatting()
        test_structured_message()
        test_combined_formatting()
        test_clean_line_breaks()
        test_no_tables()
        
        print("\n" + "=" * 50)
        print("✅ TODAS LAS PRUEBAS COMPLETADAS")
        print("=" * 50)
        
    except AssertionError as e:
        print(f"\n❌ Error en prueba: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
