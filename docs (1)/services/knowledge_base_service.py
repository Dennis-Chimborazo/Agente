import os

async def read_knowledge_base_impl(ctx, topic: str) -> str:
    filename = f"{topic}.md"
    full_path = os.path.join(ctx.deps.kb_path, filename)

    if not full_path.startswith(ctx.deps.kb_path):
        return "Error: acceso no permitido."

    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return f"No existe documentación sobre '{topic}'."


async def list_knowledge_base_topics_impl(ctx) -> list[str]:
    try:
        files = os.listdir(ctx.deps.kb_path)
        topics = [f[:-3] for f in files if f.endswith('.md')]
        return topics
    except Exception as e:
        return [f"Error al listar topics: {str(e)}"]