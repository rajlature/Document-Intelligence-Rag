# Pages are PDF page numbers (what the loader stores; page 2 = Introduction).

SOURCE = "employee_handbook2.pdf"

POSITIVE = [
    # --- seeded earlier (used to pick the threshold, so less independent) ---
    {"question": "What is the concept of time?", "pages": {4, 5}},
    {"question": "How do age, culture and emotions affect our perception of time?", "pages": {5, 7}},
    {"question": "Why is time described as a limited resource?", "pages": {5}},

    # --- plain questions ---
    {"question": "What is the Pomodoro Technique?", "pages": {12}},
    {"question": "What is the Two-Minute Rule?", "pages": {12}},
    {"question": "What is the Ivy Lee Method?", "pages": {10}},
    {"question": "What is Parkinson's Law?", "pages": {7}},

    # --- paraphrased: avoids the book's own wording ---
    {"question": "How can I stop putting things off?", "pages": {9, 22}},
    {"question": "Do some people work better early in the morning than late at night?", "pages": {6}},
    {"question": "Which apps can show me how I actually spend my day?", "pages": {13, 32}},
    {"question": "How can I cut down on phone notifications that break my concentration?", "pages": {18, 31}},

    # --- specific details ---
    {"question": "Who came up with the idea of a growth mindset?", "pages": {15}},
    {"question": "How long should I track my activities to find my time wasters?", "pages": {9}},

    # --- answers that run across a page break ---
    {"question": "How is energy management different from time management?", "pages": {5, 6}},
    {"question": "What should team leaders do to encourage good time management?", "pages": {28, 29}},
]

NEGATIVE = [
    # unrelated
    "How do I bake a chocolate cake?",
    "Who won the cricket world cup?",
    "What is the capital of France?",
    "How do I change a flat tyre on a car?",
    # close to the book's world, but not in it
    "What is the monthly salary mentioned in the document?",
    "What is the employee leave policy?",
    "How many vacation days do employees get?",
    "What does the book say about investing in the stock market?",
    "What does the book say about Kanban boards?",
    "How do I set up a Python virtual environment?",
]