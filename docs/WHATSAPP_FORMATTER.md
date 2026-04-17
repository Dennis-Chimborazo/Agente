# 📱 Guía de Formateo de Mensajes WhatsApp

Este documento explica cómo usar el sistema automático de formateo de mensajes para WhatsApp.

## ✨ Características

El sistema de formateo **automático** aplica:

- ✅ Conversión de tablas a texto plano
- ✅ Formateo de títulos con negrita
- ✅ Protección y formateo de bloques de código
- ✅ Formateo de código inline
- ✅ Limpieza de saltos de línea excesivos
- ✅ No utiliza tablas (las convierte a formato estructurado)

## 🚀 Uso Automático

Todos los mensajes enviados a WhatsApp se formatean **automáticamente**. No necesitas hacer nada especial.

```python
# Este mensaje se formateará automáticamente
await enviar_whatsapp(numero, mensaje, api_key)
```

## 📝 Estilos de Texto en WhatsApp

### Negrita (*texto*)
```python
mensaje = "Este es un *texto importante*"
```
**Resultado en WhatsApp:** Este es un **texto importante**

### Cursiva (_texto_)
```python
mensaje = "Este es un _texto en cursiva_"
```
**Resultado en WhatsApp:** Este es un _texto en cursiva_

### Tachado (~texto~)
```python
mensaje = "Este es un ~texto tachado~"
```
**Resultado en WhatsApp:** Este es un ~~texto tachado~~

### Monoespaciado (```texto```)
```python
mensaje = "Este es `código monoespaciado`"
```
**Resultado en WhatsApp:** Este es `código monoespaciado`

## 🔧 Uso Avanzado del Formateador

### Opción 1: Fontateador Manual

```python
from services.whatsapp_formatter import WhatsAppFormatter

# Formatear un mensaje completo
formatted = WhatsAppFormatter.format_message(mensaje_texto)

# Agregar énfasis a una palabra
texto_negrita = WhatsAppFormatter.add_emphasis("importante", style='bold')
texto_cursiva = WhatsAppFormatter.add_emphasis("subtítulo", style='italic')
texto_codigo = WhatsAppFormatter.add_emphasis("variable", style='monospace')

# Formatear una lista
items = ["Tarea 1", "Tarea 2", "Tarea 3"]
lista = WhatsAppFormatter.format_list(items, ordered=True)

# Construir un mensaje estructurado
mensaje = WhatsAppFormatter.format_structured_message(
    title="Reporte de Análisis",
    sections={
        "Resultados": "✅ 5 tareas completadas",
        "Riesgos": "⚠️ 2 tareas en riesgo",
        "Acciones": "🎯 Revisar urgentemente"
    },
    footer="Generado automáticamente"
)
```

### Opción 2: Función Rápida

```python
from services.whatsapp_formatter import format_for_whatsapp

mensaje_limpio = format_for_whatsapp(mensaje_sucio)
```

## 📊 Conversión Automática de Tablas

Las tablas Markdown se convierten automáticamente a formato de texto:

**Entrada (Tabla Markdown):**
```
| Tarea | Estado | Prioridad |
|-------|--------|-----------|
| Análisis | ✅ | Alta |
| Desarrollo | 🔄 | Media |
| Testing | ⏳ | Alta |
```

**Salida (Formato WhatsApp):**
```
*Tarea | Estado | Prioridad*
----------------------------------------
*Tarea:* Análisis
*Estado:* ✅
*Prioridad:* Alta

*Tarea:* Desarrollo
*Estado:* 🔄
*Prioridad:* Media

*Tarea:* Testing
*Estado:* ⏳
*Prioridad:* Alta
```

## 🎨 Combinación de Formatos

Puedes combinar múltiples estilos:

```python
mensaje = "Este es un *mensaje con _múltiples_ estilos*"
```

**Importante:** WhatsApp admite combinación de efectos, lo que permite crear mensajes muy expresivos.

## 📦 Integración en el Agente

El formateo se aplica automáticamente en el ciclo de envío:

```
Agente genera mensaje → Ciclo de Formateo → WhatsApp API → Envío
```

### Flujo en `main.py`

1. El agente genera una respuesta (puede ser Markdown, texto plano, etc.)
2. La función `enviar_whatsapp()` recibe el mensaje
3. El formateador procesa automáticamente
4. El mensaje formateado se envía a WhatsApp

## ✅ Mejores Prácticas

1. **Usa títulos claros:** El formateador los detecta y aplica negrita automáticamente
2. **Usa listas:** El formateador las preserva y formatea correctamente
3. **Evita tablas complejas:** Se convierten automáticamente, pero es mejor usar listas o texto directo
4. **Código en backticks:** `` `variable` `` se formatea como `monoespaciado`
5. **Palabras clave entre [[ ]]:** Se formatean automáticamente como **negrita**

## 🔍 Ejemplo Completo

```python
async def ejecutar_prueba():
    # El mensaje puede venir del agente o ser texto plano
    mensaje = """
# 📊 Reporte de Auditoría

## Análisis General
El tablero Trello se encuentra en estado [[CRÍTICO]].

### Problemas Detectados
- Fase 1: Retrasada por 3 días
- Fase 2: Sin asignación
- Fase 3: Bloqueos identificados

### Recomendaciones
```
1. Reasignar recursos
2. Actualizar fechas
3. Reunión urgente el viernes
```

_Generado automáticamente por el Agente_
    """
    
    # El formateo ocurre automáticamente dentro de enviar_whatsapp()
    await enviar_whatsapp(numero, mensaje, api_key)
```

## 🛠️ Solución de Problemas

### Problema: Tablas no se convierten bien
**Solución:** Usa la función `WhatsAppFormatter.format_message()` directamente

### Problema: Formato no se ve en WhatsApp
**Solución:** Verifica que uses los caracteres correctos (* _ ~ `)

### Problema: Demasiados saltos de línea
**Solución:** El formateador los limpia automáticamente (máximo 2 consecutivos)

## 📚 Referencias

- [WhatsApp Business API - Text formatting](https://www.whatsapp.com/business/downloads/locations/en_US/WhatsApp_Business_API_Setup_Manual.pdf)
- Formatos soportados: Negrita, Cursiva, Tachado, Monoespaciado
- No soporta: Tablas, imágenes inline, HTML
