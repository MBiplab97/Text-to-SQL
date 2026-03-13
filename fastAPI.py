import uvicorn
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from utils import fetch_db_context, graphrag_related_tables, generate_base_sql, validate_sql, refiner_logic, parse_response

app = FastAPI(title="Data-query [Text-to-SQL]")

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    sql_query: Optional[str]
    confidence: Optional[float]
    message: Optional[str]


@app.post("/data-query", response_model=QueryResponse)
async def text_to_sql(request: QueryRequest):
    question = request.question

    # Step 1: Input & Context Retrieval
    context = fetch_db_context(question)
    if not context:
        raise HTTPException(status_code=400, detail="Could not retrieve DB context.")

    # Step 2: Graph Relationship Retrieval
    related_tables = graphrag_related_tables(context["table"])
    context["related_tables"] = related_tables

    # Step 3: Base SQL Generation
    base_response = generate_base_sql(context, question)
    base_sql, base_reasoning, base_error = parse_response(base_response)
    if base_error:
        # Step 5: Refiner Logic (generation failure)
        refined_response = refiner_logic(error = base_error, context=context, question=question)
        refined_sql, refined_reasoning, refiner_error = parse_response(refined_response)
        if refiner_error:
            return QueryResponse(message="Could not generate SQL query due to errors.")
        # Step 6: Final Validation
        validation_score = validate_sql(refined_sql, context, refined_reasoning)
        if validation_score >= 95.0:
            return QueryResponse(sql_query=refined_sql, confidence=validation_score)
        else:
            return QueryResponse(message="Could not generate SQL query because of low confidence after refinement.")
    
    # Step 4: SQL Validation & Confidence Scoring
    validation_score = validate_sql(base_sql, context, base_reasoning)
    if validation_score >= 95.0:
        return QueryResponse(sql_query=base_sql, confidence=validation_score)
    else:
        # Step 5: Refiner Logic (low confidence)
        refined_sql = refiner_logic(error = f"Low confidence score, score is {validation_score}", context=context, question=question)
        validation_score = validate_sql(refined_sql, context, refined_reasoning)
        # Step 6: Final Validation
        if validation_score>= 95.0:
            return QueryResponse(sql_query=refined_sql, confidence=validation_score)
        else:
            return QueryResponse(message="Could not generate sql query because of low confidence after refinement.")

# Example root endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to Data-query [Text-to-SQL] API"}


if __name__ == "__main__":
   uvicorn.run("fastAPI:app", host="http://127.0.0.1", port=8000, reload=True) 