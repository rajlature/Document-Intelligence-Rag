# Evaluation questions for the fictional sample document
# data/sample_documents/brightwater_employee_handbook.pdf
#
# Pages are PDF page numbers (page 1 = cover/welcome page), checked against the
# extracted text of the generated PDF.

SOURCE = "brightwater_employee_handbook.pdf"

POSITIVE = [
    # --- plain questions ---
    {"question": "How many days of annual leave do employees get?", "pages": {3}},
    {"question": "How much is the yearly learning budget?", "pages": {4}},
    {"question": "What is the hotel limit per night when travelling to Bengaluru?", "pages": {5}},
    {"question": "How many characters must a password have?", "pages": {6}},
    {"question": "How long is the notice period for a confirmed employee?", "pages": {7}},

    # --- paraphrased: avoids the handbook's own wording ---
    {"question": "Can I roll over holidays I haven't used?", "pages": {3}},
    {"question": "What should I do if I lose my work laptop?", "pages": {6}},
    {"question": "How much does the company pay if I recommend a friend who gets hired?", "pages": {4}},
    {"question": "Which days am I expected to be in the office?", "pages": {2}},
    {"question": "Does the company cover my family's medical costs?", "pages": {4}},
    {"question": "Who can I tell if I'm being bullied at work without giving my name?", "pages": {6}},
    {"question": "How soon after a trip do I have to submit my expense claim?", "pages": {5}},

    # --- specific details ---
    {"question": "How many weeks of maternity leave are given?", "pages": {3}},
    {"question": "How often are performance reviews held, and in which months?", "pages": {7}},
    {"question": "Who approves expense claims above INR 10,000?", "pages": {5}},

    # --- answer spread over two pages (either page counts as a hit) ---
    {"question": "What equipment does the company provide, and what must I return when I leave?", "pages": {4, 7}},
]

NEGATIVE = [
    # unrelated to the document
    "How do I bake a chocolate cake?",
    "Who won the cricket world cup?",
    "How do I set up a Python virtual environment?",
    # same topic as the document, but the handbook does not say
    "Does the company offer stock options?",
    "Is dental or vision insurance covered?",
    "Is there a sabbatical program?",
    "Does Brightwater provide a company car?",
    "What is the dress code?",
    "Is there a gym membership allowance?",
    "Can I bring my dog to the office?",
]