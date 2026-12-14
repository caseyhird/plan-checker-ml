from db.supabase_client import SupabaseClient, TemplateInsert, TemplateItemInsert
import sys

template_id = sys.argv[1]
print(f"Copying template {template_id}")

supabase_client = SupabaseClient()

existing_template = supabase_client.get_template(template_id)
existing_template_items = supabase_client.get_template_items(template_id)
print(f"Found {len(existing_template_items)} items")

new_template = supabase_client.create_template(TemplateInsert(
    name=existing_template.name + " (copy)",
))
print(f"Created new template {new_template.id}")

new_template_items = [TemplateItemInsert(
    template_id=new_template.id,
    title=item.title,
    type=item.type,
    content=item.content,
    question=item.question,
) for item in existing_template_items]
supabase_client.create_template_items(new_template_items)
print(f"Created {len(new_template_items)} new items")