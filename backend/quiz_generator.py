
import re
import random
from collections import Counter


STOP_WORDS = {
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
    "about", "into", "than", "then", "also",
    "such", "there", "here", "each", "other",
    "more", "most", "some", "many", "much",
    "very", "only", "through", "however",
    "therefore", "because", "while", "according",
    "using", "used", "known", "called",
    "following", "example", "examples",
    "include", "includes", "including",
    "figure", "table", "chapter", "page",
    "section", "slide", "slides",
    "introduction", "presentation",
    "morning", "afternoon", "evening",
    "respected", "examiner", "everyone",
    "thank", "thanks", "hello", "welcome",
    "firstly", "secondly", "finally",
    "next", "above", "below", "today",
    "become", "becomes", "became",
    "help", "helps", "provides", "plays",
    "involves", "purpose", "objectives",
    "objective", "main", "research",
    "researcher", "researchers", "topic",
    "paper", "papers", "literature", "review",
    "based", "selected", "previous",
    "identified", "considered", "reported",
    "responses", "analysis", "postgraduate",
    "result", "results", "conducted",
    "study", "studies", "methodology",
    "participants", "respondents",
    "survey", "questionnaire"
}


LOW_QUALITY_WORDS = {
    "finding", "find", "agreed", "strongly",
    "statistically", "statistical",
    "first", "second", "together",
    "common", "shows", "showed",
    "forms", "value", "based",
    "navi", "mumbai", "face",
    "previous", "selected", "identified",
    "considered", "reported", "postgraduate"
}


PRESENTATION_PHRASES = [
    "good morning",
    "good afternoon",
    "good evening",
    "respected examiner",
    "hello everyone",
    "thank you for listening",
    "our research topic is",
    "this research was conducted by",
    "conducted by",
    "under the guidance of",
    "guided by",
    "presented by",
    "supervised by",
    "our team members",
    "for the literature review",
    "literature review",
    "our main objectives were"
]


# Remove these headings when they appear at the beginning
# of an extracted PDF line.
SECTION_HEADINGS = [
    "introduction and problem statement",
    "and problem statement",
    "problem statement",
    "introduction",
    "research objectives",
    "objectives",
    "methodology",
    "results and discussion",
    "conclusion",
    "references"
]


CONTEXT_RULES = [
    {
        "pattern": r"\buse\s+social\s+media\b",
        "answer": "social",
        "distractors": [
            "traditional", "online", "digital", "mass"
        ]
    },
    {
        "pattern": r"\bsocial\s+media\s+and\s+ai\s+chatbots\b",
        "answer": "media",
        "distractors": [
            "channels", "applications", "networks", "platforms"
        ]
    },
    {
        "pattern": r"\bai\s+chatbots?\s+can\s+help\b",
        "answer": "chatbots",
        "distractors": [
            "tools", "assistants", "systems", "applications"
        ]
    },
    {
        "pattern": r"\bsocial\s+interaction\b",
        "answer": "interaction",
        "distractors": [
            "communication", "relationships",
            "engagement", "behaviour"
        ]
    },
    {
        "pattern": r"\btheir\s+usage\s+patterns\b",
        "answer": "usage",
        "distractors": [
            "frequency", "engagement",
            "interaction", "communication"
        ]
    }
]


def remove_section_heading(line):
    """Remove complete section headings, not just their first word."""

    line = line.strip()

    changed = True

    while changed and line:
        changed = False

        for heading in SECTION_HEADINGS:

            pattern = (
                r"^" + re.escape(heading)
                + r"(?=\s|[:\-–—]|$)"
                + r"\s*[:\-–—]*\s*"
            )

            updated_line = re.sub(
                pattern,
                "",
                line,
                count=1,
                flags=re.IGNORECASE
            )

            if updated_line != line:
                line = updated_line.strip()
                changed = True
                break

    return line


def clean_pdf_text(text):
    """Remove slide numbers and section headings."""

    cleaned_lines = []

    numbered_heading = re.compile(
        r"^\s*(?:slide|chapter|unit|section)\s*\d+\s*"
        r"[-–—:.)]*\s*",
        re.IGNORECASE
    )

    for raw_line in text.splitlines():

        line = re.sub(r"\s+", " ", raw_line).strip()

        if not line:
            continue

        # Remove headings such as Slide 2 - Introduction.
        line = numbered_heading.sub("", line)

        # Remove the complete heading, including any remaining
        # words such as "and Problem Statement".
        line = remove_section_heading(line)

        if not line:
            continue

        if re.fullmatch(r"\d+", line):
            continue

        cleaned_lines.append(line)

    cleaned_text = " ".join(cleaned_lines)

    # Extra protection for headings joined to neighboring text.
    cleaned_text = re.sub(
        r"\b(?:introduction\s+and\s+problem\s+statement|"
        r"and\s+problem\s+statement)\b",
        " ",
        cleaned_text,
        flags=re.IGNORECASE
    )

    return re.sub(r"\s+", " ", cleaned_text).strip()


def split_into_sentences(text):
    """Extract useful sentences from PDF content."""

    text = clean_pdf_text(text)

    sentence_parts = re.split(
        r'(?<=[.!?])["”’\')\]]*\s+',
        text
    )

    cleaned_sentences = []

    for raw_sentence in sentence_parts:

        if any(
            quote in raw_sentence
            for quote in ['"', "“", "”", "‘", "’"]
        ):
            continue

        sentence = raw_sentence.strip()
        sentence = remove_section_heading(sentence)

        if not sentence:
            continue

        lower_sentence = sentence.lower()
        words = sentence.split()

        if len(words) < 9 or len(words) > 38:
            continue

        if not re.search(r"[a-zA-Z]", sentence):
            continue

        if sentence.count(",") > 5:
            continue

        if any(
            phrase in lower_sentence
            for phrase in PRESENTATION_PHRASES
        ):
            continue

        if re.match(
            r"^(slide|chapter|unit|section)\s+\d+",
            lower_sentence
        ):
            continue

        cleaned_sentences.append(sentence)

    return cleaned_sentences


def is_usable_keyword(word):

    if len(word) < 5:
        return False

    if not word.isalpha():
        return False

    if word in STOP_WORDS:
        return False

    if word in LOW_QUALITY_WORDS:
        return False

    return True


def get_keywords(text):

    words = re.findall(
        r"\b[a-zA-Z]{4,}\b",
        text.lower()
    )

    return Counter(
        word for word in words
        if is_usable_keyword(word)
    )


def extract_candidates(sentence, word_frequency):

    words = re.findall(
        r"\b[a-zA-Z]{4,}\b",
        sentence.lower()
    )

    candidates = []

    for word in words:

        if not is_usable_keyword(word):
            continue

        if word_frequency[word] > 0 and word not in candidates:
            candidates.append(word)

    return candidates


def select_correct_answer(
    sentence,
    candidates,
    word_frequency
):

    lower_sentence = sentence.lower()

    for rule in CONTEXT_RULES:

        if re.search(rule["pattern"], lower_sentence):

            answer = rule["answer"]

            if answer in candidates:
                return answer

    candidates.sort(
        key=lambda word: (
            word_frequency[word],
            len(word)
        ),
        reverse=True
    )

    return candidates[0] if candidates else None


def get_contextual_distractors(sentence, correct_word):

    lower_sentence = sentence.lower()

    for rule in CONTEXT_RULES:

        if (
            rule["answer"] == correct_word
            and re.search(rule["pattern"], lower_sentence)
        ):

            return [
                word for word in rule["distractors"]
                if word != correct_word
            ]

    return []


def get_fallback_distractors(
    correct_word,
    sentence,
    word_frequency
):

    sentence_words = {
        word.lower()
        for word in re.findall(
            r"\b[a-zA-Z]{5,}\b",
            sentence
        )
    }

    candidates = [
        word
        for word, count in word_frequency.most_common()
        if count >= 2
        and is_usable_keyword(word)
        and word != correct_word
        and word not in sentence_words
    ]

    if correct_word.endswith("s"):

        matching = [
            word for word in candidates
            if word.endswith("s")
        ]

        if len(matching) >= 3:
            candidates = matching

    elif correct_word.endswith(
        ("al", "ic", "ive", "ous", "ful")
    ):

        matching = [
            word for word in candidates
            if word.endswith(
                ("al", "ic", "ive", "ous", "ful")
            )
        ]

        if len(matching) >= 3:
            candidates = matching

    return candidates


def generate_quiz(text, number_of_questions=5):

    if not text or not text.strip():
        return []

    try:
        number_of_questions = int(number_of_questions)
    except (TypeError, ValueError):
        number_of_questions = 5

    number_of_questions = max(
        1,
        min(number_of_questions, 10)
    )

    sentences = split_into_sentences(text)

    if not sentences:
        return []

    educational_text = " ".join(sentences)
    word_frequency = get_keywords(educational_text)

    if len(word_frequency) < 4:
        return []

    questions = []
    used_answers = set()
    used_sentences = set()

    rng = random.SystemRandom()

    for sentence in sentences:

        if len(questions) >= number_of_questions:
            break

        sentence_key = sentence.lower()

        if sentence_key in used_sentences:
            continue

        candidates = extract_candidates(
            sentence,
            word_frequency
        )

        candidates = [
            word for word in candidates
            if word not in used_answers
        ]

        if not candidates:
            continue

        correct_word = select_correct_answer(
            sentence,
            candidates,
            word_frequency
        )

        if not correct_word:
            continue

        distractors = get_contextual_distractors(
            sentence,
            correct_word
        )

        if len(distractors) < 3:

            distractors = get_fallback_distractors(
                correct_word,
                sentence,
                word_frequency
            )

        if len(distractors) < 3:
            continue

        selected_distractors = rng.sample(
            distractors,
            3
        )

        option_words = selected_distractors + [correct_word]
        rng.shuffle(option_words)

        option_letters = ["A", "B", "C", "D"]

        options = [
            {
                "id": option_letters[index],
                "text": word.capitalize()
            }
            for index, word in enumerate(option_words)
        ]

        correct_position = option_words.index(correct_word)

        blank_sentence = re.sub(
            rf"\b{re.escape(correct_word)}\b",
            "________",
            sentence,
            count=1,
            flags=re.IGNORECASE
        )

        if "________" not in blank_sentence:
            continue

        questions.append({
            "question": "Complete the statement: " + blank_sentence,
            "options": options,
            "correct_answer": option_letters[correct_position],
            "explanation": sentence
        })

        used_answers.add(correct_word)
        used_sentences.add(sentence_key)

    return questions
