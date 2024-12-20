from db.supabase_client import SupabaseClient, Answer

if __name__ == "__main__":
    supabase_client = SupabaseClient()
    answers = [
        Answer(project_id="3b37bafd-082a-4714-9bfa-2de27cd85fc4", template_item_id="29d0de56-e984-4615-ae6d-870b3f619c09", content="Answer 1"),
        Answer(project_id="3b37bafd-082a-4714-9bfa-2de27cd85fc4", template_item_id="952a67de-36d0-431c-82b9-7f8464c4979a", content="Answer 2"),
    ]
    supabase_client.create_answers(answers)
