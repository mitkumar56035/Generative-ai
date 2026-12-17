from typing import TypedDict
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from docx import Document


api_key = ""
llm = ChatOpenAI(
    api_key= api_key,
    model="gpt-4o"
    )

class State(TypedDict):
    topic: str
    points: str
    answers: str
    review: str
    improved_answers: str
    docx_path: str

def llm_call(role, prompt):

    response = llm.invoke([
        ("system", role),
        ("user", prompt)
    ])

    return response.content

def agent1(s):
    print("\n===== AGENT 1: TOPIC RESEARCH =====")
    points = llm_call(
        "You are a professional research analyst.",
        f"""
        Analyze the following topic:
        {s['topic']}
        Generate 5 to 7 important points about this topic.
        Requirements:
        1. Give clear headings.
        2. Include important aspects.
        3. Avoid repeating points.
        4. Give only points, not detailed explanations.
        """
    )
    print(points)
    return {"points": points}

def agent2(s):
    print("\n===== AGENT 2: CONTENT WRITER =====")
    answers = llm_call(
        "You are a professional content writer.",
        f"""
        Topic: {s['topic']}
        Here are the points:
        {s['points']}
        Explain each point in approximately 200 words.
        Requirements:
        1. Explain every point separately.
        2. Use simple and understandable English.
        3. Give examples wherever necessary.
        4. Use headings for every point.
        5. Maintain good content quality.
        """
    )
    print(answers)
    return {"answers": answers}

def agent3(s):
    print("\n===== AGENT 3: CONTENT REVIEWER =====")
    review = llm_call(
        "You are a professional content reviewer and editor.",
        f"""
        Topic: {s['topic']}
        Original answers:{s['answers']}
        Your tasks:
        1. Compare the answers with the topic and points.
        2. Identify missing information.
        3. Identify weak explanations.
        4. Find incorrect or unclear information.
        5. Explain what improvements are needed.
        Give a detailed review.
        """
    )
    print("\nREVIEW:")
    print(review)

    improved_answers = llm_call(
        "You are an expert content editor.",
        f"""
        Topic: {s['topic']} Original answers: {s['answers']}
        Review and suggestions:{review}
        Improve the original answers using the review.
        Requirements:
        1. Correct weak explanations.
        2. Add missing information.
        3. Improve clarity and structure.
        4. Keep the original headings.
        5. Provide complete improved answers.
        """
    )
    print("\nIMPROVED ANSWERS:")
    print(improved_answers)
    return {
        "review": review,
        "improved_answers": improved_answers
    }

def agent4(s):
    print("\n===== AGENT 4: DOCUMENT GENERATOR =====")
    doc = Document()
    doc.add_heading("AI Generated Research Report", 0)
    doc.add_heading("Topic", level=1)
    doc.add_paragraph(s["topic"])

    doc.add_heading("Agent 1: Research Points", level=1)
    doc.add_paragraph(s["points"])

    doc.add_heading("Agent 2: Original Answers", level=1)
    doc.add_paragraph(s["answers"])

    doc.add_heading("Agent 3: Content Review", level=1)
    doc.add_paragraph(s["review"])

    doc.add_heading("Improved Answers", level=1)
    doc.add_paragraph(s["improved_answers"])

    file_name = "AI_Research_Report.docx"

    doc.save(file_name)
    print("\nDocument created successfully!")
    print("File:", file_name)

    return {"docx_path": file_name}

graph = StateGraph(State)

graph.add_node("agent1", agent1)
graph.add_node("agent2", agent2)
graph.add_node("agent3", agent3)
graph.add_node("agent4", agent4)


graph.add_edge(START, "agent1")
graph.add_edge("agent1", "agent2")
graph.add_edge("agent2", "agent3")
graph.add_edge("agent3", "agent4")
graph.add_edge("agent4", END)

app = graph.compile()

topic = input("Enter your topic: ")
result = app.invoke({

    "topic": topic,
    "points": "",
    "answers": "",
    "review": "",
    "improved_answers": "",
    "docx_path": ""
})
