"""Trained local TF-IDF & concept-analysis NLP engine used when no external LLM key is set."""

from __future__ import annotations

import re
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Curated multi-domain interview & study knowledge corpus
KNOWLEDGE_CORPUS: list[dict[str, Any]] = [
    # Python
    {
        "domain": "Python",
        "type": "Technical",
        "difficulty": "Easy",
        "topic": "Python Data Structures",
        "question": "What is the difference between a list and a tuple in Python?",
        "expected_concepts": ["mutability", "immutability", "memory efficiency", "hashability", "dictionary keys"],
        "reference_answer": "Lists are mutable dynamic arrays whose elements can be modified after creation, while tuples are immutable sequences. Because tuples are immutable, they have a smaller memory footprint, faster iteration, and can be used as dictionary keys or set elements when they contain hashable items.",
        "follow_up": "Can you give a practical scenario where a tuple is more appropriate than a list?",
        "tip": "Always contrast mutability with a concrete use case such as dictionary keys or fixed coordinate records.",
    },
    {
        "domain": "Python",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "Python Internals & Concurrency",
        "question": "What is the Global Interpreter Lock (GIL) in CPython, and how does it affect multithreading?",
        "expected_concepts": ["mutex", "one thread executing bytecode", "CPU-bound vs I/O-bound", "multiprocessing"],
        "reference_answer": "The GIL is a mutex in CPython that allows only one thread to execute Python bytecode at a time per process, protecting internal memory management (reference counting). It limits CPU-bound multithreaded speedups, so CPU-heavy tasks should use multiprocessing, whereas I/O-bound tasks still benefit from threads or asyncio.",
        "follow_up": "When would you choose multiprocessing or asyncio over threading in Python?",
        "tip": "Distinguish between CPU-bound workloads (use multiprocessing) and I/O-bound workloads (threading or asyncio).",
    },
    {
        "domain": "Python",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "Generators & Iterators",
        "question": "How do Python generators work, and why are they memory-efficient compared to returning a list?",
        "expected_concepts": ["yield", "lazy evaluation", "iterator protocol", "state preservation", "O(1) memory"],
        "reference_answer": "Generators use the yield keyword to produce items lazily one at a time, suspending and resuming execution state between calls. Unlike lists that materialize every element in memory upfront, generators compute values on demand using constant memory.",
        "follow_up": "How does a generator expression differ from a list comprehension?",
        "tip": "Mention lazy evaluation and constant memory usage for large streams or file processing.",
    },
    {
        "domain": "Python",
        "type": "Technical",
        "difficulty": "Hard",
        "topic": "Decorators & Closures",
        "question": "How do Python decorators work under the hood, and why should you use functools.wraps?",
        "expected_concepts": ["higher-order functions", "closures", "wrapper function", "functools.wraps", "metadata preservation"],
        "reference_answer": "A decorator is a callable that takes a function, wraps it inside an inner closure function to add behavior before or after execution, and returns the wrapper. Using @functools.wraps copies __name__, __doc__, and annotations from the original function onto the wrapper for clean debugging and introspection.",
        "follow_up": "How would you write a decorator that accepts its own configuration arguments?",
        "tip": "Explain the three-level nested function pattern for parameterized decorators.",
    },
    {
        "domain": "Python",
        "type": "Coding",
        "difficulty": "Medium",
        "topic": "Hash Maps & Complexity",
        "question": "How would you find two numbers in an unsorted list that add up to a target sum in O(n) time?",
        "expected_concepts": ["hash map / dictionary", "complement lookup", "O(n) time", "O(n) space", "single pass"],
        "reference_answer": "Iterate through the array once while storing each seen number and its index in a dictionary. For each element x, compute complement = target - x and check if complement is already in the dictionary in O(1) average time, yielding O(n) total time and O(n) space.",
        "follow_up": "How would your approach change if the input array were already sorted and space had to be O(1)?",
        "tip": "Mention the two-pointer technique when the array is sorted and extra space is constrained.",
    },
    # Computer Science & Coding
    {
        "domain": "Computer Science",
        "type": "Technical",
        "difficulty": "Easy",
        "topic": "Object-Oriented Programming",
        "question": "Explain the four pillars of Object-Oriented Programming with a practical example.",
        "expected_concepts": ["encapsulation", "abstraction", "inheritance", "polymorphism"],
        "reference_answer": "The four OOP pillars are Encapsulation (bundling data with methods and restricting direct access), Abstraction (hiding internal complexity behind simple interfaces), Inheritance (reusing and extending behavior from parent classes), and Polymorphism (allowing different classes to respond to the same interface in their own way).",
        "follow_up": "When should you prefer composition over inheritance?",
        "tip": "Give one concise real-world class hierarchy (e.g., PaymentMethod -> CardPayment/UPIPayment).",
    },
    {
        "domain": "Computer Science",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "Operating Systems",
        "question": "What is a deadlock in operating systems, and what four conditions must hold for it to occur?",
        "expected_concepts": ["mutual exclusion", "hold and wait", "no preemption", "circular wait"],
        "reference_answer": "A deadlock happens when two or more processes wait indefinitely for resources held by each other. All four Coffman conditions must hold simultaneously: Mutual Exclusion, Hold and Wait, No Preemption, and Circular Wait. Breaking any one condition prevents deadlocks.",
        "follow_up": "Which of the four Coffman conditions is easiest to break in practical software systems?",
        "tip": "Ordering lock acquisitions globally breaks Circular Wait cleanly in production code.",
    },
    # Web Development
    {
        "domain": "Web Development",
        "type": "Technical",
        "difficulty": "Easy",
        "topic": "REST APIs & HTTP",
        "question": "What makes an API RESTful, and what is the difference between PUT and PATCH?",
        "expected_concepts": ["statelessness", "resource-based URIs", "HTTP methods", "PUT full replacement", "PATCH partial update", "idempotency"],
        "reference_answer": "A RESTful API models entities as resources accessed over stateless HTTP methods (GET, POST, PUT, PATCH, DELETE). PUT replaces an entire resource idempotently, whereas PATCH applies partial updates to specific fields of a resource.",
        "follow_up": "Why is statelessness important for horizontally scaling a REST backend?",
        "tip": "Tie statelessness directly to load balancing and JWT-based authentication.",
    },
    {
        "domain": "Web Development",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "React & Browser Performance",
        "question": "How does React's reconciliation work, and why are stable keys important in lists?",
        "expected_concepts": ["virtual DOM", "diffing algorithm", "key prop", "state preservation", "avoiding array index keys"],
        "reference_answer": "React builds a lightweight Virtual DOM tree and diffs it against the previous tree during reconciliation to compute minimal DOM mutations. Stable, unique keys let React match list items across renders so state isn't misplaced or unnecessarily re-created when items are reordered or inserted.",
        "follow_up": "What bug can happen if you use the array index as a React key in a reorderable list?",
        "tip": "Explain that index keys bind component state to position rather than item identity.",
    },
    # Database Management
    {
        "domain": "Database Management",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "SQL Indexing & Performance",
        "question": "How do database indexes speed up queries, and what trade-offs do they introduce?",
        "expected_concepts": ["B-tree / hash structure", "faster reads", "slower writes", "extra storage", "selectivity"],
        "reference_answer": "Indexes maintain an auxiliary lookup structure—typically a B-Tree—so the database locates rows in O(log n) instead of scanning the full table. However, indexes consume extra disk/RAM and add overhead to INSERT, UPDATE, and DELETE operations because indexes must also be updated.",
        "follow_up": "When would you choose a composite index, and why does column order matter?",
        "tip": "Mention the leftmost prefix rule in B-Tree composite indexes.",
    },
    {
        "domain": "Database Management",
        "type": "Technical",
        "difficulty": "Easy",
        "topic": "Normalization & ACID",
        "question": "What are ACID properties in database transactions?",
        "expected_concepts": ["atomicity", "consistency", "isolation", "durability"],
        "reference_answer": "ACID guarantees reliable transactions: Atomicity ensures all-or-nothing execution, Consistency keeps database invariants valid, Isolation prevents concurrent transactions from corrupting each other's intermediate state, and Durability ensures committed writes survive crashes.",
        "follow_up": "How do SQL databases and NoSQL databases like MongoDB differ in scaling and schema design?",
        "tip": "Use a bank transfer example to illustrate Atomicity and Isolation clearly.",
    },
    # Data Science & AI
    {
        "domain": "Data Science",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "Bias-Variance Tradeoff",
        "question": "Explain the bias-variance tradeoff and how you diagnose overfitting vs underfitting.",
        "expected_concepts": ["bias (underfitting)", "variance (overfitting)", "training vs validation error", "regularization", "cross-validation"],
        "reference_answer": "High bias means the model is too simple and underfits both training and validation data. High variance means the model memorizes noise, yielding low training error but high validation error (overfitting). We balance them using cross-validation, regularization (L1/L2), more data, or pruning.",
        "follow_up": "How do L1 (Lasso) and L2 (Ridge) regularization affect model weights differently?",
        "tip": "Highlight that L1 drives irrelevant weights to zero (feature selection) while L2 shrinks weights smoothly.",
    },
    {
        "domain": "Artificial Intelligence",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "LLMs & Prompt Engineering",
        "question": "What is Retrieval-Augmented Generation (RAG), and why is it used with Large Language Models?",
        "expected_concepts": ["external knowledge retrieval", "vector embeddings", "grounding context", "reducing hallucinations", "up-to-date data"],
        "reference_answer": "RAG retrieves relevant external documents—typically via vector similarity search—and injects them into the LLM prompt at query time. This grounds answers in verified, up-to-date, or private domain data and significantly reduces hallucinations without retraining the model.",
        "follow_up": "How would you evaluate whether a RAG pipeline is failing at retrieval versus generation?",
        "tip": "Separate retrieval metrics (recall@k, context precision) from generation metrics (faithfulness, relevance).",
    },
    # Java
    {
        "domain": "Java",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "Java Collections & JVM",
        "question": "How does HashMap work internally in Java, and why must equals() and hashCode() stay consistent?",
        "expected_concepts": ["buckets / array", "hashCode bucket index", "equals collision check", "balanced tree threshold (Java 8+)", "contract"],
        "reference_answer": "Java's HashMap computes a key's hashCode to select a bucket index and uses equals() to resolve collisions inside linked lists or balanced red-black trees (since Java 8). If two equal objects have different hashCodes, HashMap looks in the wrong bucket and fails to retrieve the key.",
        "follow_up": "What happens to HashMap performance if every key returns the exact same hashCode?",
        "tip": "Mention O(n) worst-case degradation before Java 8 and O(log n) treeification in Java 8+.",
    },
    # System Design
    {
        "domain": "System Design",
        "type": "Technical",
        "difficulty": "Medium",
        "topic": "Scalability & Caching",
        "question": "How would you design a caching layer for a read-heavy web application, and what cache invalidation strategies exist?",
        "expected_concepts": ["cache-aside / write-through", "TTL expiration", "Redis / Memcached", "cache stampede", "eviction policies (LRU)"],
        "reference_answer": "Use an in-memory store like Redis with a cache-aside pattern: check cache first, fall back to the DB on a miss, and populate the cache with a TTL. Manage staleness with explicit invalidation on writes or write-through updates, and use LRU eviction plus request coalescing to avoid cache stampedes.",
        "follow_up": "What is cache penetration or a thundering herd, and how do you mitigate it?",
        "tip": "Discuss read/write ratio, TTL tuning, and LRU eviction clearly.",
    },
    # Software Development & HR
    {
        "domain": "Software Development",
        "type": "Mixed",
        "difficulty": "Medium",
        "topic": "Testing & CI/CD",
        "question": "Explain the testing pyramid and how you decide what to cover with unit tests versus integration tests.",
        "expected_concepts": ["unit tests (fast, isolated)", "integration tests (component boundaries)", "E2E tests (critical user journeys)", "mocking", "CI pipeline"],
        "reference_answer": "The testing pyramid prioritizes many fast, isolated unit tests at the base, targeted integration tests in the middle to verify database/API boundaries, and a small suite of end-to-end tests at the top for critical flows. This keeps CI fast while catching real wiring bugs.",
        "follow_up": "When can over-mocking in unit tests give false confidence?",
        "tip": "Emphasize testing behavior and contracts rather than private implementation details.",
    },
    {
        "domain": "Human Resources",
        "type": "HR",
        "difficulty": "Easy",
        "topic": "Teamwork & Conflict Resolution",
        "question": "Tell me about a time you faced a disagreement or technical challenge in a team project. How did you handle it?",
        "expected_concepts": ["situation", "task", "action", "result (STAR)", "active listening", "measurable outcome"],
        "reference_answer": "Using the STAR structure: describe the project context, the specific disagreement or bottleneck, the concrete collaborative action you took (such as comparing pros/cons objectively or prototyping both options), and the measurable positive result for the team.",
        "follow_up": "What would you do differently if you encountered a similar situation today?",
        "tip": "Structure every behavioral answer with Situation, Task, Action, and Result (STAR) and focus 60% on your Actions and Results.",
    },
    {
        "domain": "Human Resources",
        "type": "HR",
        "difficulty": "Medium",
        "topic": "Ownership & Learning Agility",
        "question": "Describe a mistake or failure in a project and what you learned from it.",
        "expected_concepts": ["accountability", "root cause", "corrective action", "process improvement", "growth mindset"],
        "reference_answer": "Own the mistake directly without blaming teammates, explain the root cause clearly, describe how you fixed it and communicated transparently, and share the safeguard (like automated tests or checklists) you introduced so it never recurred.",
        "follow_up": "How did that experience change how you approach deadlines or code reviews?",
        "tip": "Pick a real technical or coordination lesson and emphasize accountability and concrete safeguards.",
    },
]


class LocalTrainedAIEngine:
    """Offline TF-IDF + concept-coverage NLP engine trained on the interview corpus."""

    def __init__(self):
        self.corpus = KNOWLEDGE_CORPUS
        docs = [
            f"{item['domain']} {item['topic']} {item['question']} {item['reference_answer']} {' '.join(item['expected_concepts'])}"
            for item in self.corpus
        ]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(docs)

    def _find_best_match_with_score(
        self, text: str, domain: str | None = None
    ) -> tuple[dict[str, Any], float]:
        query_vec = self.vectorizer.transform([text])
        sims = cosine_similarity(query_vec, self.matrix)[0]
        ranked = sorted(
            enumerate(sims),
            key=lambda pair: (
                pair[1] + (0.18 if domain and self.corpus[pair[0]]["domain"] == domain else 0.0)
            ),
            reverse=True,
        )
        best_idx = ranked[0][0]
        return self.corpus[best_idx], float(sims[best_idx])

    def _find_best_match(self, text: str, domain: str | None = None) -> dict[str, Any]:
        best, _ = self._find_best_match_with_score(text, domain=domain)
        return best

    def generate_question(self, user_input: str) -> dict[str, Any]:
        domain_match = re.search(r"- Domain:\s*(.+)", user_input)
        diff_match = re.search(r"- Target Difficulty for this Question:\s*(.+)", user_input)
        type_match = re.search(r"- Interview Type:\s*(.+)", user_input)
        skills_match = re.search(r"CANDIDATE RESUME SKILLS:\s*(.+)", user_input)

        domain = domain_match.group(1).strip() if domain_match else "Python"
        difficulty = diff_match.group(1).strip() if diff_match else "Medium"
        interview_type = type_match.group(1).strip() if type_match else "Technical"
        is_first = "Question #1 " in user_input

        # Avoid repeating questions present in the prompt
        candidates = [
            item
            for item in self.corpus
            if item["question"] not in user_input
            and (
                item["domain"] == domain
                or (interview_type == "HR" and item["domain"] == "Human Resources")
            )
        ]
        if not candidates:
            candidates = [item for item in self.corpus if item["question"] not in user_input]
        if not candidates:
            candidates = self.corpus

        # Prefer matching difficulty or resume skills
        chosen = candidates[0]
        if skills_match and "See resume" not in skills_match.group(1):
            best = self._find_best_match(f"{domain} {skills_match.group(1)}", domain=domain)
            if best in candidates:
                chosen = best
        else:
            for c in candidates:
                if c["difficulty"] == difficulty:
                    chosen = c
                    break

        intro = (
            f"Welcome to your {domain} {interview_type.lower()} interview! Let's start with a foundational question."
            if is_first
            else "Thank you for that response. Let's continue to the next topic."
        )
        return {
            "interviewer_intro": intro,
            "question": chosen["question"],
            "topic": chosen["topic"],
            "difficulty": difficulty if difficulty in {"Easy", "Medium", "Hard"} else chosen["difficulty"],
            "expected_concepts": chosen["expected_concepts"],
        }

    def evaluate_answer(self, user_input: str) -> dict[str, Any]:
        q_match = re.search(r"INTERVIEWER QUESTION:\s*(.+?)\n\nCANDIDATE ANSWER:", user_input, re.S)
        a_match = re.search(r"CANDIDATE ANSWER:\s*(.+?)\n\nEvaluate fairly", user_input, re.S)
        domain_match = re.search(r"- Domain:\s*(.+)", user_input)
        allow_fu = "Follow-up Allowed For This Turn: YES" in user_input

        question = q_match.group(1).strip() if q_match else ""
        answer = a_match.group(1).strip() if a_match else ""
        domain = domain_match.group(1).strip() if domain_match else None

        ref = self._find_best_match(question or answer, domain=domain)
        ref_text = f"{ref['reference_answer']} {' '.join(ref['expected_concepts'])}"

        # Compute TF-IDF semantic similarity between student answer and reference answer
        vecs = self.vectorizer.transform([answer, ref_text])
        sim = float(cosine_similarity(vecs[0], vecs[1])[0][0])

        ans_lower = answer.lower()
        words = re.findall(r"\w+", ans_lower)
        word_count = len(words)

        expected = ref["expected_concepts"]
        covered = [c for c in expected if any(tok in ans_lower for tok in re.findall(r"\w+", c.lower()) if len(tok) > 2)]
        missing = [c for c in expected if c not in covered]
        coverage_ratio = len(covered) / max(1, len(expected))

        # Check for "don't know" or ultra-short non-answers
        dont_know = any(phrase in ans_lower for phrase in ["don't know", "do not know", "no idea", "not sure", "skip"])
        if dont_know or word_count < 4:
            tech, rel, comp, clar, comm = 2.0, 3.0, 1.5, 4.0, 5.0
            strengths = ["Honest response rather than guessing"] if dont_know else ["Submitted an initial response"]
            weaknesses = ["Needs core conceptual explanation and practical detail"]
            follow_up_required = False
        else:
            base = min(9.5, max(4.0, 4.5 + sim * 5.0 + coverage_ratio * 2.5))
            length_bonus = 1.0 if word_count >= 25 else (0.5 if word_count >= 12 else -0.8)
            tech = round(min(9.5, max(3.0, base)), 1)
            rel = round(min(9.5, max(4.0, base + 0.5)), 1)
            comp = round(min(9.5, max(2.5, 3.5 + coverage_ratio * 5.5 + length_bonus)), 1)
            clar = round(min(9.5, max(4.0, 6.0 + length_bonus + sim * 2.5)), 1)
            comm = round(min(9.5, max(5.0, 6.5 + length_bonus)), 1)

            strengths = [
                f"Addressed key concepts: {', '.join(covered[:3])}" if covered else "Relevant direction on the core question",
                "Clear and concise communication" if word_count >= 10 else "Direct response",
            ]
            weaknesses = (
                [f"Could elaborate more on: {', '.join(missing[:3])}"]
                if missing
                else ["Include an additional edge case or performance trade-off to reach 10/10"]
            )
            follow_up_required = allow_fu and (len(missing) >= 1 or word_count < 22)

        return {
            "technical_accuracy": tech,
            "relevance": rel,
            "completeness": comp,
            "clarity": clar,
            "communication": comm,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "missing_concepts": missing[:4],
            "improved_answer": ref["reference_answer"],
            "suggestion": ref["tip"],
            "recommended_topics": [ref["topic"]],
            "follow_up_required": follow_up_required,
            "follow_up_question": ref["follow_up"] if follow_up_required else "",
            "follow_up_topic": ref["topic"] if follow_up_required else "",
            "follow_up_expected_concepts": missing[:3] if follow_up_required else [],
        }

    def generate_report_summary(self, user_input: str) -> dict[str, Any]:
        score_match = re.search(r"Verified Overall Score.*?:\s*([\d.]+)/100", user_input)
        domain_match = re.search(r"- Domain:\s*(.+)", user_input)
        score = float(score_match.group(1)) if score_match else 70.0
        domain = domain_match.group(1).strip() if domain_match else "Technical"

        topics = [item["topic"] for item in self.corpus if item["domain"] == domain][:4]
        if not topics:
            topics = ["Core Fundamentals", "Problem Solving", "Practical Examples"]

        return {
            "executive_summary": (
                f"You completed your {domain} mock interview with an overall score of {score}/100. "
                "Your responses show a solid grasp of fundamentals, and adding deeper technical trade-offs "
                "and concrete real-world examples will elevate your performance further."
            ),
            "strengths": [
                "Maintained relevant, focused responses to interview prompts",
                "Demonstrated foundational understanding of core concepts",
                "Structured answers with clear professional communication",
            ],
            "weaknesses": [
                "Expand answers with edge cases, complexity, or memory trade-offs",
                "Include concrete real-world or project examples consistently",
            ],
            "recommended_topics": topics,
            "improvement_plan": [
                f"Revise core {domain} internals and architecture trade-offs",
                "Practice explaining concepts aloud using definition -> mechanism -> example",
                "Review the improved sample answers in this report and attempt a follow-up mock session",
            ],
        }

    def explain_mistake(self, user_input: str) -> dict[str, Any]:
        q_match = re.search(r"Question:\s*(.+)", user_input)
        question = q_match.group(1).strip() if q_match else ""
        ref = self._find_best_match(question)
        return {
            "what_went_well": "You engaged directly with the core topic of the prompt.",
            "what_was_incorrect_or_missing": (
                f"Key expected concepts to cover more explicitly include: {', '.join(ref['expected_concepts'])}."
            ),
            "what_interviewer_expected": ref["reference_answer"],
            "how_to_answer_better": ref["tip"],
        }

    def answer_study_question(self, question: str, domain: str = "General") -> dict[str, Any]:
        ref, raw_sim = self._find_best_match_with_score(
            question, domain=None if domain == "General" else domain
        )
        if raw_sim < 0.08:
            return {
                "answer": (
                    f"I am currently running in offline Local NLP mode, which covers core curated interview topics rather than open-ended queries like \"{question}\". "
                    "Enable Gemini, OpenAI, or Ollama in Profile & AI Keys to get full AI-generated answers for any arbitrary question."
                ),
                "key_points": [
                    "Connect a Gemini or OpenAI key in Profile & AI Keys for unrestricted Q&A",
                    "Use the STAR structure (Situation, Task, Action, Result) for behavioral questions",
                    "Break technical answers into Definition -> Internal Mechanism -> Trade-offs -> Example",
                ],
                "example": f"Closest curated study topic available offline: {ref['domain']} — {ref['topic']}.",
                "interview_tip": "Always explain both how a concept works and when you would choose an alternative.",
                "follow_up_suggestions": [
                    ref["question"],
                    "Explain the STAR method with an HR teamwork example",
                ],
            }
        return {
            "answer": ref["reference_answer"],
            "key_points": [f"Core Concept: {c.title()}" for c in ref["expected_concepts"][:4]],
            "example": f"Related Topic ({ref['domain']} – {ref['topic']}): Practice connecting {ref['expected_concepts'][0]} to a real project scenario.",
            "interview_tip": ref["tip"],
            "follow_up_suggestions": [
                f"Ask me for a {ref['domain']} practice question on {ref['topic']}",
                "Ask me how to structure this answer in 60 seconds",
            ],
        }

    def handle_schema_request(self, schema_name: str, user_input: str) -> dict[str, Any]:
        if schema_name == "interview_question":
            return self.generate_question(user_input)
        if schema_name == "answer_evaluation":
            return self.evaluate_answer(user_input)
        if schema_name == "final_interview_report":
            return self.generate_report_summary(user_input)
        if schema_name == "explain_mistake":
            return self.explain_mistake(user_input)
        if schema_name == "study_chatbot":
            q_match = re.search(r"STUDENT QUESTION:\s*(.+)", user_input, re.S)
            d_match = re.search(r"DOMAIN FOCUS:\s*(.+)", user_input)
            return self.answer_study_question(
                q_match.group(1).strip() if q_match else user_input,
                d_match.group(1).strip() if d_match else "General",
            )
        return {}


local_ai_engine = LocalTrainedAIEngine()
