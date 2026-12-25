
import re
from collections import Counter


def split_into_sentences(text):
    """Split extracted PDF text into readable sentences."""
    text = re.sub(r"\s+", " ", text)
    sentences = re.split(r"(?<=[.!?])\s+", text)

    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip().split()) >= 5
    ]


def summarize_text(text, max_sentences=8):
    """
    Generate an extractive summary by selecting
    important sentences from the document.
    """

    if not text or not text.strip():
        return {
            "summary": "No readable text was found in this document.",
            "key_points": [],
        }

    sentences = split_into_sentences(text)

    if not sentences:
        return {
            "summary": "Unable to generate a summary from this text.",
            "key_points": [],
        }

    stop_words = {
        "the", "is", "are", "was", "were", "a", "an",
        "and", "or", "but", "in", "on", "at", "to",
        "for", "of", "with", "by", "as", "from",
        "that", "this", "these", "those", "it", "its",
        "be", "been", "being", "has", "have", "had",
        "will", "would", "can", "could", "should",
        "may", "might", "do", "does", "did", "not",
        "their", "they", "them", "he", "she", "his",
        "her", "we", "our", "you", "your", "which",
        "who", "what", "when", "where", "how",
    }

    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())

    useful_words = [
        word for word in words
        if word not in stop_words
    ]

    word_frequency = Counter(useful_words)

    sentence_scores = []

    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(
            r"\b[a-zA-Z]{3,}\b",
            sentence.lower()
        )

        score = sum(
            word_frequency[word]
            for word in sentence_words
            if word not in stop_words
        )

        if sentence_words:
            score = score / len(sentence_words)

        sentence_scores.append((score, index, sentence))

    important_sentences = sorted(
        sentence_scores,
        key=lambda item: item[0],
        reverse=True
    )[:max_sentences]

    # Restore the original document order.
    important_sentences.sort(key=lambda item: item[1])

    key_points = [
        sentence for _, _, sentence in important_sentences
    ]

    summary = " ".join(key_points)

    return {
        "summary": summary,
        "key_points": key_points,
    }