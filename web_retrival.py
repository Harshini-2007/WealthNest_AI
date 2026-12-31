
from ddgs import DDGS
from requests import get
from bs4 import BeautifulSoup
from ddgs.exceptions import DDGSException
from urllib.parse import urlparse


# 1. Identify source authority
def identify_source(url):

    domain = urlparse(url).netloc.lower()

    official_domains = [
        "incometaxindia.gov.in",
        "incometax.gov.in",
        "indiacode.nic.in",
        "egazette.gov.in",
        "sebi.gov.in",
        "rbi.org.in",
        "sbi.co.in"
    ]

    industry_domains = [
        "amfiindia.com"
    ]

    for official_domain in official_domains:

        if domain == official_domain or domain.endswith("." + official_domain):
            return "official"

    for industry_domain in industry_domains:

        if domain == industry_domain or domain.endswith("." + industry_domain):
            return "industry"

    return "third_party"


# 2. Identify topic and prepare relevant searches
def get_search_queries(question):

    question_lower = question.lower()

    # SBI fixed deposit questions
    if any(word in question_lower for word in [
        "sbi", "premature withdrawal", "penal interest",
        "fd withdrawal", "fixed deposit withdrawal"
    ]):

        return [
            question,
            "site:sbi.co.in premature withdrawal term deposit penal interest",
            "SBI term deposit premature withdrawal penalty official rules"
        ]

    # Income tax questions
    elif any(word in question_lower for word in [
        "tax", "section 50aa", "income tax",
        "capital gains", "tax slab", "tax saving"
    ]):

        return [
            question,
            "Section 50AA Income Tax Act India official",
            "site:incometax.gov.in Section 50AA specified mutual fund",
            "site:indiacode.nic.in Income Tax Act Section 50AA"
        ]

    # Mutual fund questions
    elif any(word in question_lower for word in [
        "mutual fund", "debt fund", "equity fund",
        "sip", "fund category"
    ]):

        return [
            question,
            "site:sebi.gov.in mutual fund regulations India",
            "site:amfiindia.com debt mutual fund investor information"
        ]

    # Banking questions
    elif any(word in question_lower for word in [
        "bank", "deposit", "fd", "fixed deposit",
        "interest rate", "term deposit"
    ]):

        return [
            question,
            "site:rbi.org.in bank deposit directions India",
            "official bank fixed deposit rules India"
        ]

    # General financial questions
    else:

        return [
            question,
            "Indian personal finance official government guidelines",
            "site:rbi.org.in financial consumer information India"
        ]


# 3. Search the web
def search_web(query, max_results=5):

    results = []

    queries = get_search_queries(query)

    try:

        with DDGS() as ddgs:

            for search_query in queries:

                print("\nTrying:", search_query)

                try:

                    search_results = ddgs.text(
                        search_query,
                        region="in-en",
                        max_results=max_results,
                        backend="bing"
                    )

                    for result in search_results:

                        url = result.get("href")

                        if url and not any(
                            item["url"] == url for item in results
                        ):

                            results.append({
                                "title": result.get("title"),
                                "url": url,
                                "snippet": result.get("body"),
                                "source_type": identify_source(url)
                            })

                    if results:
                        break

                except DDGSException as error:

                    print("Search attempt failed:", error)
                    continue

    except Exception as error:

        print("Search service error:", error)

    return results


# 4. Fetch webpage content
def fetch_webpage(url):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:

        response = get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # Remove unnecessary website elements
        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript",
            "iframe"
        ]):

            element.decompose()

        # Prefer the main content
        main_content = (
            soup.find("main")
            or soup.find("article")
            or soup.body
            or soup
        )

        text = main_content.get_text(
            separator=" ",
            strip=True
        )

        # Clean excessive spaces
        text = " ".join(text.split())

        return text[:12000]

    except Exception as error:

        print("Webpage fetching error:", error)
        return None


# 5. Create a web document
def create_web_document(result):

    content = fetch_webpage(result["url"])

    if not content:
        return None

    return {
        "text": content,
        "metadata": {
            "source": result["url"],
            "title": result["title"],
            "snippet": result["snippet"],
            "source_type": result["source_type"]
        }
    }


# 6. Retrieve relevant web documents
def get_web_documents(query, max_results=5):

    documents = []

    # Search based on the user's actual question
    search_results = search_web(query, max_results)

    for result in search_results:

        print("\nFetching:", result["title"])

        document = create_web_document(result)

        if document:
            documents.append(document)

    return documents


# 7. Main program
if __name__ == "__main__":

    question = input("\nAsk WealthNest: ")

    documents = get_web_documents(question)

    print("\n========== RETRIEVED WEB DOCUMENTS ==========")

    if not documents:

        print("No webpages could be retrieved.")

    for i, document in enumerate(documents, start=1):

        print(f"\n--- Document {i} ---")

        print("Title:", document["metadata"]["title"])
        print("Source:", document["metadata"]["source"])
        print("Source Type:", document["metadata"]["source_type"])

        print("\nContent:")
        print(document["text"][:2000])
