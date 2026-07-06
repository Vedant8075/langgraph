from langgraph.graph import StateGraph,START,END
from typing import TypedDict


class BatsmanState(TypedDict):
    runs: int
    balls: int
    fours: int
    sixes: int
    strike_rate: float
    bpd:float
    boundary_percentage: float
    summary:str


graph = StateGraph(BatsmanState)

def calculate_sr(state:BatsmanState):
    if state["balls"]==0:
        return state
    strike_rate = (state["runs"]/state["balls"])*100
    return {"strike_rate": strike_rate}


def calculate_bpd(state:BatsmanState):
    if state["balls"]==0:
        return state
    bpd = state["runs"]/state["balls"]
    return {"bpd": bpd}


def calculate_boundary_percentage(state:BatsmanState):
    if state["balls"]==0:
        return state
    total_boundaries = state["fours"] * 4 + state["sixes"] * 6
    boundary_percentage = (total_boundaries / state["runs"]) * 100 if state["runs"] != 0 else 0.0
    return {"boundary_percentage": boundary_percentage}

def summary(state:BatsmanState):
    summary= f"Runs: {state['runs']}, Balls: {state['balls']}"
    return {"summary": summary}

graph.add_node("calculate_sr",calculate_sr)
graph.add_node("calculate_bpd",calculate_bpd)
graph.add_node("calculate_boundary_percentage",calculate_boundary_percentage)
graph.add_node("summary",summary)

graph.add_edge(START,"calculate_sr")
graph.add_edge(START,"calculate_bpd")
graph.add_edge(START,"calculate_boundary_percentage")

graph.add_edge("calculate_sr","summary")
graph.add_edge("calculate_bpd","summary")     
graph.add_edge("calculate_boundary_percentage","summary")

graph.add_edge("summary",END)

workflow = graph.compile()

result=workflow.invoke(
    {
        "runs": 100,
        "balls": 50,   
        "fours": 10,
        "sixes": 5,
    }
)

print(result)