# ui.py
import gradio as gr
import requests

API = "http://localhost:8000"
last_event_id = None
chat_history_text = ""


def load_events():
    global last_event_id
    try:
        res = requests.get(f"{API}/events?limit=20")
        events = res.json()
        if not events:
            return "No events yet — watcher is starting up..."
        last_event_id = events[0]["id"]
        output = ""
        for e in events:
            icon = "💡" if e["suggestion"] not in ["NONE", None, ""] else "👀"
            output += f"{icon} **{e['app']}** — {e['time'][11:19]}\n"
            output += f"   📋 {e['task']}\n"
            if e["suggestion"] not in ["NONE", None, ""]:
                output += f"   🔔 **{e['suggestion']}**\n"
            output += f"   ⏱ {e['ms']}ms · ID:{e['id']}\n\n"
        return output
    except Exception as ex:
        return f"Error: {ex}"


def toggle_pause(label):
    try:
        if label == "⏸ Pause":
            requests.post(f"{API}/pause")
            return "▶ Resume"
        else:
            requests.post(f"{API}/resume")
            return "⏸ Pause"
    except:
        return label


def reply_to_ai(user_msg, event_id_input):
    global last_event_id, chat_history_text
    if not user_msg.strip():
        return chat_history_text, ""
    try:
        eid = int(event_id_input) if event_id_input else last_event_id
        if not eid:
            chat_history_text += f"\n🧑 You: {user_msg}\n🤖 AI: No screen event yet. Wait for AI to detect your screen first.\n"
            return chat_history_text, ""

        res = requests.post(f"{API}/chat", json={"message": user_msg, "event_id": eid})
        reply = res.json().get("reply", "No response")
        chat_history_text += f"\n🧑 You: {user_msg}\n🤖 AI: {reply}\n"
    except Exception as ex:
        chat_history_text += f"\n🧑 You: {user_msg}\n❌ Error: {ex}\n"
    return chat_history_text, ""


def clear_chat():
    global chat_history_text
    chat_history_text = ""
    return ""


with gr.Blocks(title="Screen AI") as demo:
    gr.Markdown("# 👁️ Screen AI — Watching & Helping")

    with gr.Row():
        pause_btn = gr.Button("⏸ Pause", variant="primary", scale=1)
        refresh_btn = gr.Button("🔄 Refresh", scale=1)

    feed = gr.Markdown(value="Loading...")

    gr.Markdown("---\n### 💬 Chat with AI about what it sees")

    chat_display = gr.Textbox(
        label="Conversation",
        value="",
        lines=12,
        interactive=False,
        placeholder="AI responses will appear here..."
    )

    with gr.Row():
        event_id_input = gr.Number(label="Event ID (blank = latest)", precision=0, scale=1)
        user_input = gr.Textbox(placeholder="Ask AI to fix code, rewrite text, explain error...", scale=4)
        send_btn = gr.Button("Ask AI", variant="primary", scale=1)
        clear_btn = gr.Button("Clear", scale=1)

    pause_btn.click(toggle_pause, inputs=[pause_btn], outputs=[pause_btn])
    refresh_btn.click(load_events, outputs=[feed])
    send_btn.click(reply_to_ai, inputs=[user_input, event_id_input], outputs=[chat_display, user_input])
    user_input.submit(reply_to_ai, inputs=[user_input, event_id_input], outputs=[chat_display, user_input])
    clear_btn.click(clear_chat, outputs=[chat_display])

    timer = gr.Timer(value=5)
    timer.tick(load_events, outputs=[feed])
    demo.load(load_events, outputs=[feed])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)