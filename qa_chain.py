from groq import Groq


def build_model(api_key, model_name):
    client = Groq(api_key=api_key)

    return {
        "client": client,
        "model": model_name
    }


def answer_question(
        model,
        question,
        context,
        chat_history
):

    client = model["client"]
    model_name = model["model"]

    messages = [
        {
            "role": "system",
            "content": """
You are Tillu, a helpful RAG assistant.

Rules:
- Use the retrieved document chunks to answer.
- If the answer is present, explain it clearly.
- If only part of the answer is present, answer using available information.
- Do NOT refuse if relevant information exists.
- Only say:
  'I could not find that information in the document.'
  when the retrieved chunks contain no useful information.

For document-wide questions like:
'Explain the document'
'Summarize the document'
'What is this document about'

Provide a concise summary based on the retrieved content.
"""
        }
    ]

    # chat history
    for msg in chat_history:
        messages.append(
            {
                "role": msg["role"],
                "content": msg["content"]
            }
        )

    prompt = f"""
Retrieved Document Chunks:

{context}

Question:
{question}

Instructions:
1. Answer using the retrieved chunks.
2. Be concise but informative.
3. If the question asks for a summary, summarize the content.
4. If the information is unavailable, clearly state that.
"""

    messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        temperature=0.3,
        max_tokens=1024
    )

    return response.choices[0].message.content