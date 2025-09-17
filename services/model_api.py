from openai import OpenAI

client = OpenAI(
    base_url = "http://YOUR_URL",
    api_key = "YOUR API KEY HERE."
)

def api_call(messages):
    try:
        completions = client.chat.completions.create(
            model = "MODEL NAME",
            messages = messages,
            n=1,
            temperature=0.7,
            timeout=1200
        )
        return [choice.message.content for choice in completions.choices]
    except:
        return "test api return."

def call_gpt(history, prompt):
    return api_call(history+[{"role":"user", "content":prompt}])

if __name__ == "__main__":
    ret = call_gpt([], "你是谁？")
    print(ret)
    breakpoint()
