
# WealthNest RAG Evaluation Dataset
from rag import generate_answer
from retrieve import retrieve_documents
from google import genai
from dotenv import load_dotenv
import os
load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

EVALUATION_MODEL = "gemini-3.5-flash-lite"
def check_groundedness(question, answer, retrieved_documents):

    evidence = ""

    for i, result in enumerate(retrieved_documents, start=1):

        evidence += f"""
        Document {i}:
        Source: {result['metadata']['source']}
        Page: {result['metadata']['page']}
        Content: {result['document']}
        """

    prompt = f"""
    You are an independent evaluator checking a financial chatbot.

    QUESTION:
    {question}

    RETRIEVED EVIDENCE:
    {evidence}

    CHATBOT ANSWER:
    {answer}

    
    Evaluate the answer using the following rules:

    1. Claims presented as PDF-based facts must be supported by retrieved PDF evidence.
    2. External web information is acceptable only when clearly identified as external.
    3. Third-party information must not be presented as officially verified.
    4. Check whether important details from the retrieved PDF evidence are missing.
    5. Mark unsupported claims as FAIL only when they are presented as established facts without adequate evidence or qualification.
    6. If the chatbot correctly admits missing information, do not penalize it for not knowing.
    Check:
    1. Are the factual claims supported by the evidence?
    2. Are there any invented or unsupported facts?
    3. Are important details from the evidence missing?

    Return your result in exactly this format:

    STATUS: PASS or FAIL
    UNSUPPORTED CLAIMS: None or list the unsupported claims
    MISSING DETAILS: None or list important missing details
    REASON: Brief explanation
    """

    response = client.models.generate_content(
        model=EVALUATION_MODEL,
        contents=prompt
    )

    return response.text
test_cases = [

    {
        "question": "What are the premature withdrawal rules for an SBI FD?",
        "expected_source": "sbi_fd_rules.pdf",
        "expected_page": 41,
        "expected_status": "SUFFICIENT"
    },

    {
        "question": "What is the exact penal interest percentage charged by SBI for premature FD withdrawal?",
        "expected_source": "sbi_fd_rules.pdf",
        "expected_page": 41,
        "expected_status": "INSUFFICIENT"
    },

    {
        "question": "What happens to interest when an SBI FD is prematurely closed for renewal?",
        "expected_source": "sbi_fd_rules.pdf",
        "expected_page": 42,
        "expected_status": "SUFFICIENT"
    },

    {
        "question": "What is the mandate requirement for premature withdrawal of a joint SBI FD?",
        "expected_source": "sbi_fd_rules.pdf",
        "expected_page": 24,
        "expected_status": "SUFFICIENT"
    },

    {
        "question": "What are the basic principles of financial planning?",
        "expected_source": "Financial Education Booklet - English.pdf",
        "expected_page": None,
        "expected_status": "SUFFICIENT"
    },

    {
        "question": "What is the current SBI FD interest rate for every tenure?",
        "expected_source": None,
        "expected_page": None,
        "expected_status": "INSUFFICIENT"
    }

]

from retrieve import retrieve_documents


def evaluate_retrieval():

    passed = 0
    scored_tests = 0

    print("\n========== WEALTHNEST RETRIEVAL EVALUATION ==========")

    for i, test in enumerate(test_cases, start=1):

        question = test["question"]
        expected_source = test["expected_source"]
        expected_page = test["expected_page"]

        print(f"\nTest {i}: {question}")

        results = retrieve_documents(question, n_results=3)

        found = False

        for result in results:

            source = result["metadata"]["source"]
            page = result["metadata"]["page"]

            print(f"Retrieved: {source}, Page {page}")

            if (
                expected_source is not None
                and source == expected_source
                and (
                    expected_page is None
                    or page == expected_page
                )
            ):
                found = True

        if expected_source is None:
            print("Retrieval check: Needs manual verification")

        else:
            scored_tests += 1

            if found:
                print("Retrieval check: PASS")
                passed += 1

            else:
                print("Retrieval check: FAIL")

    print("\n========== EVALUATION SUMMARY ==========")

    print("Total tests:", len(test_cases))
    print("Scored retrieval tests:", scored_tests)
    print("Retrieval tests passed:", passed)

    accuracy = (passed / scored_tests) * 100 if scored_tests else 0

    print("Retrieval accuracy:", round(accuracy, 2), "%")



def evaluate_groundedness():

    test_questions = [
        "What are the premature withdrawal rules for an SBI FD?",
        "What is the exact penal interest percentage charged by SBI for premature FD withdrawal?",
        "What happens to interest when an SBI FD is prematurely closed for renewal?"
    ]

    print("\n========== AUTOMATED GROUNDEDNESS EVALUATION ==========")

    for i, question in enumerate(test_questions, start=1):

        print(f"\nTest {i}: {question}")

        # Step 1: Retrieve PDF evidence
        retrieved = retrieve_documents(question, n_results=3)

        # Step 2: Generate chatbot answer
        answer = generate_answer(question)

        # Step 3: Evaluate answer against retrieved evidence
        result = check_groundedness(
            question,
            answer,
            retrieved
        )

        print("\nGroundedness Evaluation:")
        print(result)

        print("\n" + "-" * 60)


if __name__ == "__main__":

    evaluate_retrieval()

    evaluate_groundedness()

