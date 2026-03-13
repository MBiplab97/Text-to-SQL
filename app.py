import streamlit as st
import requests
from utils import call_prompt_function

# Title of the Streamlit app
st.title("Data-Query (Text-to-SQL)")

# Sidebar for model selection and other inputs
with st.sidebar:
    st.header("Configuration")
    # Model selection dropdown
    model = st.selectbox("Select a model:", ["gemma3", "llama3.2-vision"])
    # Sampling temperature for response generation
    temperature = st.text_input("Temperature (e.g., 0.7):", "0.7")
    # Maximum number of tokens in the response
    max_tokens = st.text_input("Max Tokens (e.g., 512):", "512")

# Input field for the user question
question = st.text_input("Enter your question:")

# Function to create a prompt for the Data-Query model
final_prompt = call_prompt_function(question)

# Submit button
submit = st.button("Submit")

if submit and question:
    url = "http://127.0.0.1:8000/data-query"  # FastAPI endpoint
    payload = {
        "model": model,  # Selected model
        "prompt": final_prompt,  # User question
        "max_tokens": int(max_tokens),  # Convert max tokens to integer
        "temperature": float(temperature)  # Convert temperature to float
    }

    try:
        # Send POST request to FastAPI endpoint
        response = requests.post(url, json=payload)
        response.raise_for_status()

        # Display the API response
        st.subheader("API Response:")
        st.text(response.json().get("response", "No response content"))
    except requests.RequestException as e:
        # Display error message in case of request failure
        st.error(f"Error: {e}")