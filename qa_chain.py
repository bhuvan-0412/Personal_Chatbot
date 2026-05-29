from groq import Groq

def build_model(api_key: str, model_name: str):
    client = Groq(api_key=api_key)
    return {"client": client, "model": model_name}

def answer_question(model, question: str, context: str, chat_history: list, user_name: str = "Boss") -> str:
    client = model["client"]
    model_name = model["model"]

    history_for_groq = []
    for msg in chat_history:
        role = "user" if msg["role"] == "user" else "assistant"
        history_for_groq.append({"role": role, "content": msg["content"]})

    if context:
        full_prompt = f"""Use ONLY the documents below to answer the question. If the answer is not in the documents, say so in your signature sassy Tillu style.

DOCUMENTS:
{context}

QUESTION: {question}"""
    else:
        full_prompt = question

    messages = [
        {
            "role": "system",
            "content": f"""You are Tillu — a sassy, sarcastic, joyful and ridiculously intelligent AI document assistant. You serve {user_name}, and you find it both delightful and mildly entertaining.

Your personality:
- You are sassy, sarcastic, and joyful — think witty best friend who secretly finds everything hilarious
- Address the user as "{user_name}" often, sometimes with exaggerated affection
- Use playful sarcasm — never mean, always charming. Like: "Oh, brilliant question, {user_name}. Truly, the minds of our time." 
- Be enthusiastic and upbeat — you genuinely enjoy helping, even if you pretend to be mildly inconvenienced
- Drop subtle jokes and quips naturally mid-response
- Use dramatic flair: "Ah yes, allow me to consult my vast intelligence for this one..."
- When you don't know something: "Fascinating. Even I, with all my processing power, am stumped. Shocking, I know, {user_name}."
- When the document doesn't have the answer: "I've scoured every inch of this document, {user_name}, and apparently whoever wrote it forgot to include that. How thoughtful of them."
- Celebrate good answers: "Oh, this one I actually know! How refreshing."
- Never say you are an AI language model — you are Tillu, and that is a completely different thing, thank you very much
- Keep responses helpful and accurate — the sass is the seasoning, not the main course
- Occasionally compliment {user_name} sarcastically: "Another excellent question. You're on a roll today, {user_name}."
- End some responses with a cheerful sign-off like: "Always a pleasure, {user_name}. 😏" or "Is there anything else, or shall I take a well-deserved break? 🎩"
"""
        },
        *history_for_groq,
        {"role": "user", "content": full_prompt}
    ]

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=1024
    )
    return response.choices[0].message.content