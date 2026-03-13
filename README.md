# DataQuery

DataQuery is an AI-powered query engine that enables non-technical users to retrieve data from an enterprise SQL Server simply by typing questions in natural language. It leverages Large Language Models (LLMs) combined with a Retrieval-Augmented Generation (Graph RAG) approach, using pre-indexed schema metadata and a few representative query examples to dynamically generate precise SQL queries. This approach democratizes data access, eliminates reliance on data engineering teams, and accelerates decision-making while ensuring accurate query generation grounded in the actual database schema.

By integrating Graph RAG, the solution dynamically retrieves relevant schema and metadata at runtime to reduce hallucinations and improve accuracy. Unlike standard LLM-only methods, this framework generates contextually correct SQL even in complex, enterprise-scale schemas, ensuring that each query is both semantically aligned with user intent and syntactically valid for the actual database structure. To further improve reliability, the system uses a Refiner logicinspired by the MAC-SQL approach. If an executed SQL query fails or encounters an error, the Refiner automatically takes the original question, schema details, the failed SQL, and the error message to generate a corrected query. This process repeats until a valid SQL executes successfully or a retry threshold is reached, significantly reducing query execution failures.

## High level Architecture 

1. **User Question:** User asks a question in plain English.
2. **Vector Search:** An embedding of the user's question is created and sent to Azure AI Search for vector search.
3. **Retrieval Result:** The top-ranked results from Azure AI Search are sent to the Decomposer Prompt Template.
4. **Initial SQL Generation:** The Decomposer System Message is sent to the Language Model (OpenAI GPT-3.5 Turbo) for initial SQL query generation.
5. **SQL Execution:** The initial SQL query is executed.
6. **Error Check:** If there’s an error in the SQL execution, the process proceeds to the next steps (6a, 6b, 6c), else it proceeds to step 7.
6a. **Error Handling:** The initial SQL query, database error, user question, and retrieved context are sent to the Refiner Prompt Template.
6b. **Refined SQL Generation:** The Refiner System Message is sent to the Language Model for refined SQL query generation.
6c. **Refined SQL Execution:** The refined SQL query is executed. If there is error or no error, the process proceeds to step 7.
7. **Response to User:** The SQL query (initial or refined as applicable) and its result are sent to the user. If there’s an error with the refined SQL, a user-defined error message is sent.


A. **Data Source:** Gather table schema, column descriptions, business context, and few-shot examples from Azure Blob Storage and/or Data Bricks and/or Data Warehouse.  
B. **Index Creation:** Define the index structure, create vector embedding, and load into Azure AI Search.
![HLD](flow_diagrams/hld.jpg)


## Refiner Logic 
![BaseQuery-BaseError](flow_diagrams/BaseQuery-BaseError.jpg)


**Q: Provide a detailed explanation of the challenge or new business opportunity along with the proposed solution and a comprehensive implementation plan.**
In many organizations, business users cannot access insights quickly because they rely on data engineering teams to understand complex schemas and write accurate SQL. This dependency slows decision-making. In our solution, the user types a question, and the system consults an index of table and column metadata, combining this with few-shot SQL examples within a Graph RAG framework. The solution retrieves the most relevant schema context, reducing errors common in conventional text-to-SQL systems, especially over enterprise-scale schemas. The LLM generates the query, which is executed securely against the SQL Server database, and results are displayed in 3–5 seconds. If execution fails, the Refiner component automatically diagnoses the error and regenerates the SQL until a correct version is found or retry limits are met. Implementation involves extracting and indexing schema metadata, building a performant retrieval component, integrating Graph RAG with Refiner-based error correction, creating a secure SQL execution layer, designing a user-friendly UI, and implementing robust logging and monitoring to track accuracy and system performance.

**Q: Explicitly outline how your idea is innovative and what are the benefits of implementing it. Highlight the potential it has to be scaled up effectively and generate sustainable long-term value.**
Our solution is innovative because it combines schema-aware prompting and Graph RAG retrieval to dynamically ground SQL generation in real-world database metadata while adding an automated Refiner mechanism to detect and correct faulty queries without manual intervention. This approach improves accuracy over static LLM prompting, especially for large enterprise schemas with complex relationships, and it does so without expensive model retraining. Benefits include faster access to insights, reduced dependency on specialized data engineering teams, and democratized data access across departments. The modular architecture supports scaling to multiple databases, integrating additional data sources, and continuously ingesting schema updates. Over time, the retrieval index, example library, and Refiner error-handling logic improve, making the system smarter, more accurate, and increasingly valuable.

**Q: How does your idea ensure secure and responsible use of AI? Do you see any risks and how will you mitigate the same?**
Security is maintained via role-based access control at both the application and database layers, with all prompts, queries, and responses logged for full audit trails. To guard against inaccurate SQL generation, the system uses automated SQL validation checks, the Refiner error-correction process, and continuous tuning of the Graph RAG retrieval logic. To prevent sensitive schema exposure, retrieval prompts are constrained by access controls and metadata gating. To address potential schema drift, the system periodically refreshes its index and updates its example set. By combining Graph RAG grounding, automated refinement, and strict access controls, the solution delivers accurate, fast, and responsible AI-driven data access.
