import urllib.request, json, sys

def qwen(prompt, port=11092, system="You are an expert UE5 Blueprint and Python developer. Output only code, no explanations, no markdown fences."):
    payload = json.dumps({
        "model": "qwen",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1200,
        "temperature": 0.15,
        "chat_template_kwargs": {"enable_thinking": False}
    }).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=payload, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]

if __name__ == "__main__":
    if len(sys.argv) > 1:
        prompt = open(sys.argv[1]).read()
    else:
        prompt = "Write hello world in Python"
    print(qwen(prompt))
