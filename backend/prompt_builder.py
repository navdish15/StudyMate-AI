
def build_rag_prompt(question, retrieved_chunks):
    """
    Build a prompt using the student's question
    and relevant information retrieved from PDFs.
    """

    if not retrieved_chunks:
        return """
You are StudyMate AI, a student learning assistant.

No relevant information was found in the uploaded document.

Tell the student:
"I couldn't find relevant information about this question
in your uploaded PDF."
"""

    context = ""

    for index, chunk in enumerate(retrieved_chunks, start=1):
        metadata = chunk["metadata"]

        context += f"""
Source {index}
File: {metadata['file_name']}
Page: {metadata['page_number']}
Content:
{chunk['text']}

"""

    prompt = f"""
You are StudyMate AI, a helpful student learning assistant.

Answer the student's question using ONLY the information
provided in the document context below.

Rules:
1. Use simple and beginner-friendly language.
2. Give a clear and understandable explanation.
3. Do not invent facts or information.
4. If the answer is not available in the context,
   clearly say that the uploaded document does not contain
   enough information to answer.
5. Mention the source filename and page number.
6. Organize longer answers using bullet points.

DOCUMENT CONTEXT:
{context}

STUDENT QUESTION:
{question}

ANSWER:
"""

    return prompt
