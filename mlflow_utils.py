import mlflow
import time

# Set tracking URI (local)
mlflow.set_tracking_uri("http://127.0.0.1:5000")

def start_run():
    mlflow.set_experiment("Multilingual_Agent_Project")
    mlflow.start_run()
    return time.time()

def log_data(user_input, output, start_time):
    end_time = time.time()
    latency = end_time - start_time

    mlflow.log_param("input", user_input)
    mlflow.log_metric("latency", latency)

    # Save output as artifact
    with open("response.txt", "w", encoding="utf-8") as f:
        f.write(output)
    mlflow.log_artifact("response.txt")

def end_run():
    mlflow.end_run()