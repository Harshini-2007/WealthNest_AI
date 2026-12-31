# 💰 WealthNest AI
### A Reliable AI-Powered Financial Assistant

WealthNest AI is an AI-powered financial assistant prototype designed to make financial information more accessible, personalised and trustworthy.

It combines Retrieval-Augmented Generation (RAG), structured financial data, deterministic calculations and evidence-based responses to reduce financial misinformation and help users understand financial decisions.

## 🎯 The Problem

Financial decisions often involve complex information, multiple investment options and tax implications.

Traditional AI chatbots can:
- Generate unsupported financial information.
- Make assumptions when essential details are missing.
- Produce numerical answers without transparent calculations.
- Fail to distinguish verified information from estimates.

**Our vision:** Build a financial assistant that prioritises reliability, transparency and user trust.

## 💡 What Makes WealthNest AI Different?

Unlike a conventional financial chatbot, WealthNest AI focuses on making financial exploration reliable and accessible.

**1. Explore Before Connecting**

Users can explore financial concepts and hypothetical investment scenarios without connecting their bank accounts.

**2. Three Distinct User Modes**

The application provides three experiences for different financial needs:

- **Explore Mode:** Answers general financial questions using retrieved financial documents and web information.
- **Demo Mode:** Allows users to explore synthetic family financial records, enter hypothetical investment values, compare scenarios and visualise outcomes.
- **Personal Mode:** Provides a dedicated experience for future secure financial account integration. Live account integration is not yet implemented.

**3. Calculations Instead of Guesswork**

Python-based deterministic functions handle supported financial calculations rather than relying on the language model to invent numerical results.

**4. Guided Financial Conversations**

The chatbot asks follow-up questions when information is missing instead of immediately generating an answer.

**5. Transparency and Trust**

The system communicates assumptions, evidence limitations and uncertainty. When information cannot be verified, it avoids presenting unsupported conclusions.

## ⭐ Seven Core Pillars

### 1. Adaptive AI
Adapts responses based on the selected mode and available financial context.

### 2. Dual-Source RAG
Combines two sources of financial context:
- General financial knowledge from documents and web retrieval.
- Synthetic family financial information stored in SQLite.

### 3. Evidence Layer
Uses retrieved documents and web sources to support financial responses with relevant evidence.

### 4. Reasoning & Trust Engine
Identifies missing information, explains assumptions and uses deterministic Python calculations for supported scenarios.

### 5. Guided Financial Interaction
Uses follow-up questions and guided inputs to collect essential information before answering.

### 6. Before-and-After Visualisation
Displays investment comparisons, estimated maturity amounts and financial outcomes through charts.

### 7. Hallucination Prevention
Includes safeguards for insufficient evidence, unsupported numerical claims and uncertain financial information.

## 🖥️ Application Screenshots

### Explore Mode
<!-- Add Explore Mode screenshot here -->
<img width="951" height="371" alt="Screenshot 2026-12-31 133806" src="https://github.com/user-attachments/assets/c136c174-69e7-47d9-b67d-9f88147ab744" />

### Demo Mode

<img width="947" height="396" alt="Screenshot 2026-12-31 134607" src="https://github.com/user-attachments/assets/be9e2a66-0b2f-4042-bc8b-6cd8ce0cf8ae" />
<img width="1920" height="1080" alt="Screenshot (1310)" src="https://github.com/user-attachments/assets/1e675bd4-3eaa-42b5-98fc-8ae3093ec3f6" />


### Personal Mode
<!-- Add Personal Mode screenshot here -->
<img width="1920" height="1000" alt="Screenshot (1309)" src="https://github.com/user-attachments/assets/8d9f9aaa-c065-4a98-b415-ff411b5be0c8" />

### FD vs Debt Fund Comparison
<!-- Add FD vs Debt Fund comparison screenshot here -->
<img width="1920" height="1080" alt="Screenshot (1314)" src="https://github.com/user-attachments/assets/c5c79f8f-e644-4f1b-bfde-d1c0c9fedacf" />
<img width="1920" height="1080" alt="Screenshot (1312)" src="https://github.com/user-attachments/assets/d1eb8cf6-4286-49fb-a9a9-8e9499993df7" />

![FD vs Debt Fund Comparison](screenshots/fd-debt-comparison.png)

### Financial Visualisation
<!-- Add investment comparison chart screenshot here -->
<img width="1920" height="1080" alt="Screenshot (1311)" src="https://github.com/user-attachments/assets/61e75728-7864-43c6-bb27-7caff07cccef" />

![Financial Visualisation](screenshots/financial-visualisation.png)

## 🧠 Example Use Case

**User question:**

"How much tax will I save if I move this FD into a debt fund?"

Instead of immediately generating a numerical answer, WealthNest AI:

1. Requests the investment amount.
2. Collects the investment period and expected returns.
3. Asks for the assumed tax rate.
4. Requests confirmation of the debt fund's tax classification based on fund documentation.
5. Collects the purchase date.
6. Performs supported calculations using Python.
7. Displays estimated post-tax values and explains the limitations.

The result is an illustrative comparison, not a claim of actual tax savings.

## 🏗️ Technical Architecture

1. **User Interface:** Streamlit receives user questions and inputs.
2. **Question Processing:** Identifies the query type and selected mode.
3. **Information Retrieval:** Retrieves relevant financial documents, web information or structured database records.
4. **Calculation Engine:** Performs supported numerical calculations using Python.
5. **LLM Response Generation:** Gemini generates explanations using the available context.
6. **Visualisation:** Streamlit displays financial comparisons and charts.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Programming Language | Python |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Structured Database | SQLite |
| Document Processing | PyPDF |
| Data Handling | Pandas |
| Web Retrieval | DDGS, BeautifulSoup |

## 📂 Project Structure

```text
WealthNest-AI/
│
├── app.py
├── rag.py
├── retrieve.py
├── embedding.py
├── chunking.py
├── index.py
├── ingest.py
├── database.py
├── calculations.py
├── comparison.py
├── evaluation.py
├── web_retrival.py
├── modes.py
│
├── documents/
├── wealthnest.db
├── .gitignore
└── README.md
```

## 🧪 Evaluation and Reliability

The prototype includes an evaluation module to examine:
- Retrieval relevance.
- Evidence-grounded responses.
- Handling of insufficient information.
- Numerical calculation consistency.
- Hallucination prevention.

The evaluation approach is designed to go beyond checking whether a chatbot produces an answer. It also examines whether the answer is supported by the available evidence.

## 🔐 Privacy and Limitations

- Family financial records used in Demo mode are synthetic.
- Live bank-account integration is not implemented.
- Personal mode is currently a placeholder.
- Tax comparisons use simplified assumptions and are educational estimates.
- The prototype does not replace professional financial or tax advice.

## 🔮 Future Scope

- Secure financial account integration with explicit user consent.
- More comprehensive and current tax-rule validation.
- Expanded RAG evaluation and automated testing.
- Improved source verification and document freshness checks.
- More advanced financial planning and investment analysis.

## 🏆 Project Information

**Project:** WealthNest AI  
**Challenge:** WealthNest National Case Study Challenge 2026  

## Author
Harshini Perumal
BE AIML , NMIT
---

*Building financial AI that prioritises trust, transparency and reliability.*
