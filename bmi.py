from langgraph.graph import StateGraph,START,END
from typing import TypedDict


class BMIstate(TypedDict):
    weight: float
    height: float
    bmi: float


graph = StateGraph(BMIstate)

def calculate_bmi(state: BMIstate) -> BMIstate:
    weight = state["weight"]
    height = state["height"]
    bmi = weight / (height ** 2)
    state["bmi"] = bmi
    return state


graph.add_node("calculate_bmi",calculate_bmi)
graph.add_edge(START,"calculate_bmi")
graph.add_edge("calculate_bmi",END)

workflow=graph.compile()

result=workflow.invoke({
    "weight":89,
    "height":1.2
})

print(result)
