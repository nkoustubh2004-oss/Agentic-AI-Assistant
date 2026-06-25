import time
import gradio as gr
import mlflow

from router import AgentRouter
from config import MLFLOW_ENABLED

# ===========================================
# Router
# ===========================================

router = AgentRouter()

# ===========================================
# Chat Function
# ===========================================

def chat(message, history):

    if history is None:
        history = []

    start = time.time()

    try:

        response = router.run(message)

    except Exception as e:

        response = f"Error : {str(e)}"

    latency = round(time.time() - start, 2)

    # ---------------------------------------
    # MLflow Logging
    # ---------------------------------------

    if MLFLOW_ENABLED:

        try:

            with mlflow.start_run(nested=True):

                mlflow.log_param("User Query", message)

                mlflow.log_metric(
                    "Latency",
                    latency
                )

                mlflow.log_metric(
                    "Response Length",
                    len(response)
                )

        except Exception:

            pass

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": response})

    return (
        history,
        history,
        f"{latency} sec",
        ""
    )


# ===========================================
# Clear Chat
# ===========================================

def clear():

    return [], [], "", ""


# ===========================================
# UI
# ===========================================

with gr.Blocks(title="Agentic AI Assistant") as demo:

    gr.Markdown(
        """
# 🤖 Agentic AI Assistant

Powered by **Groq + Intelligent Routing**

### Features

- 💬 Conversational AI
- 🌍 Web Search
- 🧮 Calculator
- 📊 MLflow Monitoring
- ⚡ Fast Routing
"""
    )

    chatbot = gr.Chatbot(
        height=520,
    )

    history = gr.State([])

    latency_box = gr.Textbox(
        label="Response Time",
        interactive=False
    )

    with gr.Row():

        textbox = gr.Textbox(
            placeholder="Ask anything...",
            scale=8
        )

        send = gr.Button(
            "Send",
            variant="primary",
            scale=1
        )

    clear_btn = gr.Button("Clear Chat")

    send.click(
        fn=chat,
        inputs=[textbox, history],
        outputs=[chatbot, history, latency_box, textbox]
    )

    textbox.submit(
        fn=chat,
        inputs=[textbox, history],
        outputs=[chatbot, history, latency_box, textbox]
    )

    clear_btn.click(
        fn=clear,
        outputs=[chatbot, history, latency_box, textbox]
    )

demo.launch()