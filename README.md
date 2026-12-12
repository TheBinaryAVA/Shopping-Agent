# Autonomous Multimodal Shopping Agent

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/Orchestration-LangChain-1C3C3C.svg)](https://www.langchain.com/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57.svg)](https://www.sqlite.org/)

An end-to-end, tool-augmented **Multimodal AI Shopping Agent** built with **LangChain**, **Vision-Language Models**, **SQLite**, and **Streamlit**. Inspired by conversational commerce assistants (such as Amazon Rufus), the system translates unstructured text queries and uploaded product images into constraint-filtered catalog searches, aggregated review verification, and deterministic order execution.

---
## Overview & Core Capabilities

* **Natural-Language Constraint Search:** Parses multi-attribute buying intent (keywords, price ceilings, organic/dietary flags, and minimum rating thresholds) into structured database queries.
* **Multimodal Visual Product Search:** Encodes user-uploaded product images (`Base64`) and extracts structured product attributes via a Vision-Language Model to match catalog inventory.
* **Deterministic Rating Aggregation:** Offloads review scoring (`AVG(rating)`, `COUNT(*)`) to relational SQL queries rather than LLM estimation, eliminating numerical hallucination.
* **Guardrailed Order Execution:** Enforces human-in-the-loop confirmation before writing transactions to the `orders` table, while rejecting out-of-scope prompts and fabricated product IDs.
* **Stateful Conversational UI:** Maintains multi-turn session context (`st.session_state`) in Streamlit so users can refine searches, compare shortlisted items, and check out by item index.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Presentation["Presentation Layer (Streamlit)"]
        UI["Chat & Image Upload UI\n(app.py)"]
        Session["Conversation Memory\n(st.session_state.messages)"]
    end

    subgraph VisionPipeline["Multimodal Ingestion Pipeline"]
        Encoder["Base64 Image Encoder"]
        VisionLLM["Vision-Language Model\n(Attribute Extraction)"]
    end

    subgraph AgentOrchestration["Agent Control Plane (LangChain)"]
        Agent["Tool-Calling Shopping Agent\n(System Prompt + Guardrails)"]
        SearchTool["Tool: search_products\n(query, max_price, is_organic)"]
        RatingTool["Tool: get_rating\n(product_id / batch IDs)"]
        CheckoutTool["Tool: checkout\n(product_id)"]
    end

    subgraph DataLayer["Data & Persistence Layer"]
        ReviewsAPI["Data Access Module\n(reviews_api.py)"]
        SQLite[("SQLite Relational Store\n(store.db)")]
    end

    UI <-->|Read / Append Turns| Session
    UI -->|Uploaded Image| Encoder --> VisionLLM -->|JSON Product Attributes| Agent
    UI <-->|User Query & Agent Response| Agent

    Agent -->|1. Retrieve Candidates| SearchTool --> SQLite
    Agent -->|2. Verify Ratings| RatingTool --> ReviewsAPI --> SQLite
    Agent -->|3. Confirmed Order| CheckoutTool --> SQLite
