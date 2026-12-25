
def generate_answer(question, retrieved_chunks):
    """
    Create a grounded answer using information
    retrieved from the student's uploaded PDF.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_chunks:
        return {
            "answer": (
                "I couldn't find relevant information "
                "about this question in your uploaded PDF."
            ),
            "sources": []
        }

    answer_parts = []
    sources = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        metadata = chunk["metadata"]

        answer_parts.append(
            f"{index}. {chunk['text'].strip()}"
        )

        source = {
            "file_name": metadata["file_name"],
            "page_number": metadata["page_number"]
        }

        if source not in sources:
            sources.append(source)

    answer = (
        "Here is the relevant information from your PDF:\n\n"
        + "\n\n".join(answer_parts)
    )

    return {
        "answer": answer,
        "sources": sources
    }
