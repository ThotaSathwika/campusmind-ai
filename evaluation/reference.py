"""Warm CPU reference profile. Run on an isolated host with two free model slots."""
from src import rag
from evaluation import evaluate

original_api = rag.api


def warm_request(endpoint, body=None):
    if endpoint in ("/api/chat", "/api/embed"):
        body = dict(body)
        body["keep_alive"] = "15m"
        body["options"] = dict(body.get("options", {}), num_thread=2, num_batch=512)
    return original_api(endpoint, body)


if __name__ == "__main__":
    rag.api = warm_request
    evaluate.main(reference=True)
