
import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
import time

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# Streamlit configuration
st.set_page_config(
    page_title="AI Unit Test Generator",
    page_icon="🧪",
    layout="wide"
)

st.title("🧪 AI Unit Test Case Generator")
st.write(
    "Generate unit test cases and detect bugs "
    "in Python programs using Google Gemini AI."
)

# Check API key
if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

# Initialize Gemini client
client = genai.Client(api_key=api_key)


# Gemini API function with retry mechanism
def generate_response(prompt):

    models = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite"
    ]

    for model in models:

        for attempt in range(3):

            try:

                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                return response.text

            except Exception as e:

                error = str(e)

                if "503" in error or "UNAVAILABLE" in error:

                    time.sleep(2 ** attempt)
                    continue

                if "429" in error or "RESOURCE_EXHAUSTED" in error:

                    time.sleep(5)
                    continue

                raise e

    raise Exception(
        "All available Gemini models are temporarily busy. "
        "Please try again later."
    )


# Bug Detection Function
def detect_bugs(code):

    prompt = f"""
    You are an expert Python software engineer.

    Analyze the following Python program and detect bugs.

    Python Code:
    {code}

    Provide the analysis in the following format:

    1. Code Summary:
       Explain what the program does.

    2. Syntax Errors:
       Identify syntax errors if present.

    3. Logical Errors:
       Identify incorrect logic if present.

    4. Runtime Errors:
       Identify possible runtime errors.

    5. Security Issues:
       Identify security vulnerabilities if present.

    6. Bug Report:
       List all identified bugs with their explanations.

    7. Suggested Improvements:
       Explain how to improve the program.

    8. Corrected Code:
       Provide the complete corrected Python code.

    If no bugs are found, clearly mention that.

    Do not claim that you executed the program.
    """

    return generate_response(prompt)


# Unit Test Generation Function
def generate_tests(code):

    prompt = f"""
    You are an expert Python software testing engineer.

    Generate unit test cases for the following Python program.

    Python Code:
    {code}

    Requirements:

    1. Use Python unittest framework.
    2. Generate at least 5 test cases.
    3. Include normal test cases.
    4. Include boundary test cases.
    5. Include invalid input test cases.
    6. Include exception handling test cases where applicable.
    7. Explain each test case.
    8. Provide expected output for each test.
    9. Generate complete executable Python test code.
    10. Use appropriate assertions.

    Return the answer in this format:

    A. Program Summary

    B. Test Case Table:
       Test Case ID
       Test Description
       Input
       Expected Output

    C. Complete Python unittest Code

    D. Explanation of Test Code

    Important:
    Make sure the generated test code uses the actual
    function and class names from the provided program.

    Do not claim that you executed the tests.
    """

    return generate_response(prompt)


# Create tabs
tab1, tab2 = st.tabs([
    "🔍 Bug Detection",
    "🧪 Unit Test Generation"
])


# BUG DETECTION SECTION
with tab1:

    st.header("AI Bug Detection")

    code = st.text_area(
        "Enter Your Python Code",
        height=250,
        placeholder="Paste your Python program here..."
    )

    if st.button("Detect Bugs", type="primary"):

        if not code.strip():

            st.warning("Please enter Python code first.")

        else:

            try:

                with st.spinner("AI is analyzing your code..."):

                    result = detect_bugs(code)

                st.success("Bug Analysis Completed!")

                st.subheader("Bug Detection Report")

                st.markdown(result)

                st.download_button(
                    label="Download Bug Report",
                    data=result,
                    file_name="bug_detection_report.txt",
                    mime="text/plain"
                )

            except Exception as e:

                st.error(f"Error: {e}")


# UNIT TEST GENERATION SECTION
with tab2:

    st.header("AI Unit Test Case Generator")

    test_code = st.text_area(
        "Enter Your Python Program",
        height=250,
        placeholder="Paste your Python program here..."
    )

    if st.button("Generate Unit Tests", type="primary"):

        if not test_code.strip():

            st.warning("Please enter Python code first.")

        else:

            try:

                with st.spinner("AI is generating unit test cases..."):

                    result = generate_tests(test_code)

                st.success("Unit Test Cases Generated Successfully!")

                st.subheader("Generated Unit Test Cases")

                st.markdown(result)

                st.download_button(
                    label="Download Unit Test Cases",
                    data=result,
                    file_name="generated_unit_tests.txt",
                    mime="text/plain"
                )

            except Exception as e:

                st.error(f"Error: {e}")


# Footer
st.divider()

st.markdown(
    "Developed using Python, Streamlit and Google Gemini AI"
)
